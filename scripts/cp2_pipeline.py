"""Private, recoverable Google sources -> features -> fixed CP2 model workflow.

No Google source edits, permanent warehouse writes, model fitting or automatic
provider fallback. Only validated runs update the local last-success pointer.
"""
from __future__ import annotations

import argparse
import contextlib
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import sys
import time
import uuid
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'outputs/cp2-v2/live_pipeline'
LOCAL = ZoneInfo('Asia/Kuala_Lumpur')
MAX_SOURCE_AGE_SECONDS = 300
STAGES = ['sources', 'weather', 'features', 'predictions', 'prospective']


class IncompleteProspectiveCoverage(ValueError):
    """The source refresh completed but the audited cohort cannot be evaluated."""

    def __init__(self, audit):
        super().__init__('Prospective eligibility changed; inspect private drift audit before evaluation')
        self.summary = {key: audit[key] for key in ('logged_services', 'extracted_services', 'changed_services')}


def utcnow():
    return datetime.now(timezone.utc)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    try:
        with temporary.open('x', encoding='utf-8') as handle:
            json.dump(value, handle, indent=2, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def private(path):
    result = Path(path).resolve()
    if not result.is_relative_to((ROOT/'outputs').resolve()):
        raise ValueError('Pipeline customer data must stay inside ignored outputs')
    return result


@contextlib.contextmanager
def pipeline_lock(base):
    """OS lock releases on process death; the lock file need not be deleted."""
    base.mkdir(parents=True, exist_ok=True)
    with (base/'.lock').open('a+b') as handle:
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError('Another CP2 pipeline process holds the run lock') from None
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == 'nt':
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def source_stage(run_dir):
    from dotenv import load_dotenv
    try:
        from scripts import load_calendar_bronze as calendar
        from scripts import operational_bronze_core as core
        from scripts import operational_source_contracts as contracts
        from scripts.prospects_source_contract import EXPECTED_HEADERS
    except ModuleNotFoundError:
        import load_calendar_bronze as calendar
        import operational_bronze_core as core
        import operational_source_contracts as contracts
        from prospects_source_contract import EXPECTED_HEADERS
    load_dotenv(ROOT/'.env')
    # The approved extractor checks live workbook titles, headers and pagination.
    # Its profiling output is suppressed; only aggregate receipts are published.
    with contextlib.redirect_stdout(io.StringIO()):
        source = runpy.run_path(str(ROOT/'scripts/profile_b2b_sales_payments.py'),
            init_globals={'include_all_approved_tabs': True})
    snapshots = {}
    for tab, frame in source['frames'].items():
        headers = EXPECTED_HEADERS if tab == '2026' else contracts.HEADERS[tab]
        prefix = 'prospects_2026' if tab == '2026' else contracts.PREFIXES[tab]
        # SALES A4 is an unused decorative cell, observed changing from a
        # number to free text. It is not a mapped field. Preserve its actual
        # value privately; every other positional header remains strict.
        headers = list(headers)
        header_variations = []
        if tab == 'B2B FOLLOW UP':
            # Reviewed 14 Oct: two explicit call columns inserted before durations.
            expanded = headers[:20] + ['Call 1', 'Call 2'] + headers[20:]
            actual_headers = [' '.join(v.split()) for v in source['header_maps'][tab].values()]
            if actual_headers == expanded:
                headers = expanded
                header_variations.append('b2b_call_columns_v2')
        if tab == 'SALES':
            actual = ' '.join(source['header_maps'][tab]['source_column_001'].split())
            if actual != headers[0]:
                headers[0] = actual
                header_variations.append('source_column_001')
        header_map = source['header_maps'][tab]
        if tab == 'SALES':
            # The live sheet added two payment summaries after column AG.
            # Keep the original Bronze positions so downstream SQL reads the same fields.
            actual_headers = [' '.join(value.split()) for value in header_map.values()]
            extra = ['TOTAL PAID (PAYMENTS)', 'BALANCE']
            if actual_headers == headers[:33] + extra + headers[33:]:
                retained = list(header_map)[:33] + list(header_map)[35:]
                columns = [f'source_column_{index:03d}' for index in range(1, len(headers) + 1)]
                frame = frame[['source_sheet_row', *retained]].rename(columns=dict(zip(retained, columns, strict=True)))
                header_map = dict(zip(columns, (header_map[key] for key in retained), strict=True))
                header_variations.append('sales_payment_summary_columns')
        snapshot = core.prepare_snapshot(tab, frame, header_map,
            source['source_lineage'][tab], headers, prefix)
        snapshot['metadata']['nonsemantic_header_variations'] = header_variations
        snapshot['schema'] = [field.to_api_repr() for field in snapshot['schema']]
        snapshots[tab] = snapshot
    if set(snapshots) != set(contracts.HEADERS) | {'2026'}:
        raise ValueError('Approved Sheets tab inventory is incomplete')
    targets = calendar._targets(calendar._local_path(os.getenv('NOMOBUG_GOOGLE_METADATA'),
        'data/profiles/google_source_metadata.json'))
    day = utcnow().astimezone(LOCAL).date()
    events = calendar._fetch(targets, calendar.DEFAULT_START, day)
    snapshot = calendar._snapshot(events, targets, calendar.DEFAULT_START, day)
    snapshot.pop('schema')
    snapshot['source_calendar_ids'] = [target['id'] for target in targets]
    atomic_json(run_dir/'sheets_private.json', {'snapshots': snapshots})
    atomic_json(run_dir/'calendar_private.json', snapshot)
    timestamps = [x['metadata']['extracted_at'] for x in snapshots.values()]
    timestamps.append(snapshot['metadata']['extracted_at'])
    parsed_timestamps = [datetime.fromisoformat(value.replace('Z', '+00:00')) for value in timestamps]
    receipt = {'source': 'Google Calendar + Google Sheets', 'calendar_count': 6,
        'calendar_rows': len(events), 'sheet_tabs': len(snapshots),
        'sheet_rows': {tab: len(x['records']) for tab, x in snapshots.items()},
        'extracted_at_utc': max(parsed_timestamps).isoformat(), 'earliest_extraction_at_utc': min(parsed_timestamps).isoformat(),
        'complete_calendar_inventory': True, 'calendar_coverage_start': '2000-01-01',
        'calendar_coverage_end_requested': day.isoformat(),
        'complete_outcomes_through': (day-timedelta(days=1)).isoformat(),
        'calendar_sha256': digest(run_dir/'calendar_private.json'),
        'sheets_sha256': digest(run_dir/'sheets_private.json')}
    receipt['snapshot_sha256'] = hashlib.sha256((receipt['calendar_sha256']+
        receipt['sheets_sha256']).encode()).hexdigest()
    atomic_json(run_dir/'source_receipt.json', receipt)
    return receipt


def weather_stage(run_dir):
    try:
        from scripts.callback_live_weather import refresh
    except ModuleNotFoundError:
        from callback_live_weather import refresh
    day = utcnow().astimezone(LOCAL).date()
    cache = BASE/'weather_cache'/day.isoformat()
    if (cache/'weather_receipt.json').exists():
        receipt = read(cache/'weather_receipt.json')
        if digest(cache/'weather_private.json') != receipt['input_sha256']:
            raise ValueError('Weather cache integrity changed')
    else:
        # Partial fetches are kept inside the run. Cache is published only complete.
        attempt_dir = run_dir/('weather_attempt_'+uuid.uuid4().hex[:8])
        receipt = refresh(attempt_dir, day)
        cache.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(attempt_dir/'weather_private.json', cache/'weather_private.json')
        atomic_json(cache/'weather_receipt.json', receipt)
    shutil.copyfile(cache/'weather_private.json', run_dir/'weather_private.json')
    atomic_json(run_dir/'weather_receipt.json', receipt)
    return receipt


def feature_stage(run_dir):
    try:
        from scripts.callback_live_features import derive
    except ModuleNotFoundError:
        from callback_live_features import derive
    deadline_path=run_dir/'collection_deadline.json'
    deadline=read(deadline_path)['feature_deadline_utc'] if deadline_path.exists() else None
    result = derive(read(run_dir/'calendar_private.json'),
        read(run_dir/'sheets_private.json')['snapshots'], run_dir/'features',
        weather_records=read(run_dir/'weather_private.json'), now=utcnow(),deadline=deadline)
    atomic_json(run_dir/'feature_receipt.json', result)
    return result


def prediction_stage(run_dir):
    try:
        from scripts import cp2_model as model
        from scripts import freeze_callback_prospective as prospective
    except ModuleNotFoundError:
        import cp2_model as model
        import freeze_callback_prospective as prospective
    _, bundle = model.current_bundle()
    path = run_dir/'features/predictors/dataset_input.json'
    rows = prospective.b.load_dataset_input(path)
    if rows.empty:
        atomic_json(run_dir/'predictions_receipt.json', {'scored_services': 0})
        return {'scored_services': 0}
    staged = run_dir/('scores_'+uuid.uuid4().hex+'.csv')
    result = model.predict(bundle, path, staged)
    os.replace(staged, run_dir/'scores_private.csv')
    result.pop('output', None)
    result['scores_sha256'] = digest(run_dir/'scores_private.csv')
    atomic_json(run_dir/'predictions_receipt.json', result)
    return result


def event_keys_for_anchors(run_dir, frame, *, mapping=False):
    if frame.empty:
        return {} if mapping else []
    old = read(ROOT/'outputs/cp2-v2/source_refresh_20260927/old_calendar_private.json')
    old_ids = {(row['calendar_id'], row['event_id']): row['calendar_event_row']
               for row in old['records']}
    calendar_rows = {}
    for row in read(run_dir/'calendar_private.json')['records']:
        identity = (row['calendar_id'], row['event_id'])
        encoded = json.dumps(identity, separators=(',', ':')).encode()
        stable_id = old_ids.get(identity, -int(hashlib.sha256(encoded).hexdigest()[:15], 16)-1)
        if stable_id in calendar_rows:
            raise ValueError('Current Calendar identity or stable ID duplicated')
        calendar_rows[stable_id] = row
    keys = {}
    for _, anchor in frame.iterrows():
        original = calendar_rows.get(int(anchor['anchor_event_row']))
        if original is None:
            raise ValueError('Scored anchor has no current Calendar event identity')
        identity = '|'.join([str(original['calendar_id']),str(original['event_id']),
                             str(original['start_raw']),str(original['end_raw'])])
        keys[int(anchor['anchor_event_row'])] = hashlib.sha256(identity.encode()).hexdigest()
    if len(keys) != len(frame) or len(set(keys.values())) != len(frame):
        raise ValueError('Multiple scored anchors share one Calendar event identity')
    return keys if mapping else sorted(keys.values())


def recheck_calendar_events(run_dir, selected):
    """Confirm selected Calendar records have not changed since pre-end fetch."""
    try:
        from scripts import load_calendar_bronze as calendar
    except ModuleNotFoundError:
        import load_calendar_bronze as calendar
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env')
    targets = calendar._targets(calendar._local_path(os.getenv('NOMOBUG_GOOGLE_METADATA'),
        'data/profiles/google_source_metadata.json'))
    today = utcnow().astimezone(LOCAL).date()
    latest = {(row['calendar_id'],row['event_id']):row
              for row in calendar._fetch(targets, today, today)}
    if len(latest) < len(selected):
        raise ValueError('Post-end Calendar recheck inventory incomplete')
    raw = read(run_dir/'calendar_private.json')
    by_identity = {(row['calendar_id'],row['event_id']):row for row in raw['records']}
    old = read(ROOT/'outputs/cp2-v2/source_refresh_20260927/old_calendar_private.json')
    old_ids = {(row['calendar_id'],row['event_id']): row['calendar_event_row']
               for row in old['records']}
    by_row = {}
    for identity,row in by_identity.items():
        encoded = json.dumps(identity, separators=(',', ':')).encode()
        stable_id = old_ids.get(identity, -int(hashlib.sha256(encoded).hexdigest()[:15],16)-1)
        by_row[stable_id] = identity
    for _,anchor in selected.iterrows():
        identity = by_row.get(int(anchor['anchor_event_row']))
        prior = by_identity.get(identity)
        current = latest.get(identity)
        if not prior or not current or any(prior.get(field) != current.get(field)
                for field in calendar.FIELDS if field != 'calendar_event_row'):
            raise ValueError('Calendar service changed between feature snapshot and post-end verification')
    return {'verified_event_count':len(selected), 'rechecked_at_utc':utcnow().isoformat(),
            'calendar_inventory_count':len(latest)}


def prospective_stage(run_dir):
    import pandas as pd
    try:
        from scripts import cp2_model as model
        from scripts import freeze_callback_prospective as prospective
    except ModuleNotFoundError:
        import cp2_model as model
        import freeze_callback_prospective as prospective
    _, bundle = model.current_bundle()
    manifest, _ = prospective.load_bundle(bundle)
    existing_input = run_dir/'prospective_input/dataset_input.json'
    existing_receipt = run_dir/'prospective_source_receipt.json'
    if existing_receipt.exists():
        # A retry reuses immutable original inputs; never manufactures a new
        # prediction timestamp for an already committed record.
        result = prospective.score(bundle, existing_input, BASE/'prospective_logs',
            source_receipt=read(existing_receipt))
        result['logged_event_keys'] = event_keys_for_anchors(run_dir,
            prospective.b.load_dataset_input(existing_input))
        atomic_json(run_dir/'prospective_receipt.json', result)
        return result
    frame = prospective.b.load_dataset_input(run_dir/'features/predictors/dataset_input.json')
    from scripts import cp2_collection_policy as collection
    collection_protocol = collection.load(ROOT)
    now = utcnow()
    receipt = read(run_dir/'source_receipt.json')
    if (now-prospective.timestamp(receipt['extracted_at_utc'])).total_seconds() > MAX_SOURCE_AGE_SECONDS:
        raise ValueError('Source snapshot older than five minutes; begin a fresh run')
    result = {'logged_rows': 0, 'outcomes_available': False, 'cohort_start': manifest['cohort_start'],
        'cohort_end': manifest['cohort_end'], 'earliest_final_evaluation_date': manifest['earliest_final_evaluation_date']}
    if frame.empty:
        result['reason'] = 'no_matched_paid_service_anchors'
    else:
        start = pd.to_datetime(frame['service_start_at'], utc=True)
        finish = pd.to_datetime(frame['service_end_at'], utc=True)
        anchors = pd.to_datetime(frame['anchor_date']).dt.normalize()
        cohort_end = max(manifest['cohort_end'], collection_protocol['cohort_end']) if collection_protocol else manifest['cohort_end']
        cohort = anchors.between(pd.Timestamp(manifest['cohort_start']), pd.Timestamp(cohort_end))
        target_start = (anchors+pd.Timedelta(days=1)).dt.tz_localize(LOCAL).dt.tz_convert('UTC')
        capture = pd.Series([collection.capture_at(s.to_pydatetime(), e.to_pydatetime(), collection_protocol)
            for s,e in zip(start,finish)], index=frame.index, dtype='datetime64[ns, UTC]')
        eligible = cohort & capture.le(now) & capture.ge(now-timedelta(seconds=240)) & start.le(finish) & target_start.gt(now)
        result.update(cohort_anchors_in_refresh=int(cohort.sum()), eligible_now=int(eligible.sum()),
            past_cohort_anchors_outside_logging_gate=int((cohort & finish.le(now) & ~eligible).sum()))
        selected = frame.loc[eligible].copy()
        event_key_by_row = event_keys_for_anchors(run_dir, selected, mapping=True)
        keys_for_selected = sorted(event_key_by_row.values())
        recheck = recheck_calendar_events(run_dir, selected) if not selected.empty else None
        already = []
        bundle_sha = digest(bundle/'bundle.json')
        for index, row in selected.iterrows():
            canonical = [str(row['population']), str(row['sales_record_id']),
                pd.Timestamp(row['anchor_date']).strftime('%Y-%m-%dT00:00:00.000')]
            key = '|'.join(canonical)
            path = BASE/'prospective_logs'/(hashlib.sha256(key.encode()).hexdigest()+'.json')
            if path.exists():
                prior = read(path)
                bound = prior.get('source_receipt', {}).get('calendar_event_keys_by_prediction_key', {})
                if (prior.get('record_sha256') != prospective.record_digest(prior)
                        or prior.get('bundle_sha256') != bundle_sha
                        or bound.get(key) != event_key_by_row[int(row['anchor_event_row'])]):
                    raise ValueError('Prior prospective log integrity or model differs')
                already.append(index)
        result['already_logged_rows'] = len(already)
        selected = selected.drop(index=already)
        if not selected.empty:
            now = utcnow()
            selected['prediction_at'] = now.isoformat()
            source_time = prospective.timestamp(receipt['extracted_at_utc'])
            weather_time = prospective.timestamp(read(run_dir/'weather_receipt.json')['extracted_at_utc'])
            selected['feature_snapshot_at'] = max(source_time, weather_time).isoformat()
            prospective.b.persist_dataset_input(selected, run_dir/'prospective_input')
            input_path = run_dir/'prospective_input/dataset_input.json'
            evidence = dict(receipt, feature_input_sha256=digest(input_path),
                prediction_generated_at_utc=now.isoformat(), run_id=run_dir.name)
            evidence['post_end_calendar_recheck'] = recheck
            evidence['calendar_event_keys_by_prediction_key'] = {
                '|'.join([str(row['population']),str(row['sales_record_id']),
                    pd.Timestamp(row['anchor_date']).strftime('%Y-%m-%dT00:00:00.000')]):
                event_key_by_row[int(row['anchor_event_row'])] for _,row in selected.iterrows()}
            atomic_json(run_dir/'prospective_source_receipt.json', evidence)
            new_policy_rows = selected.service_start_at.map(lambda value: collection.active(collection_protocol, value))
            if new_policy_rows.any() and not new_policy_rows.all():
                raise ValueError('One scoring batch cannot mix collection timing protocols')
            protocol_path = ROOT/'config/cp2_october10_cohort.json' if new_policy_rows.all() else None
            if protocol_path:
                evidence['collection_protocol_sha256'] = collection_protocol['protocol_sha256']
                evidence['collection_timing_policy'] = collection.TIMING
                # Retain the legacy recheck key for receipt compatibility, but
                # explicitly identify the pre-end check for overnight services.
                evidence['calendar_recheck_phase'] = ('pre_end_overnight' if
                    (pd.to_datetime(selected.service_end_at,utc=True)>now).any() else 'post_end')
                atomic_json(run_dir/'prospective_source_receipt.json', evidence)
            result.update(prospective.score(bundle, input_path, BASE/'prospective_logs',
                source_receipt=evidence, protocol_path=protocol_path))
        else:
            result['reason'] = 'no_service_inside_frozen_prospective_time_gate'
        result['logged_event_keys'] = keys_for_selected
    result['eligible_anchor_event_keys'] = event_keys_for_anchors(run_dir, frame)
    audit_path = run_dir/'features/collection_candidates_private.json'
    if audit_path.exists():
        diagnostics = pd.DataFrame(read(audit_path))
        if not diagnostics.empty:
            dates = pd.to_datetime(diagnostics.event_date_local).dt.date
            diagnostics = diagnostics.loc[dates >= now.astimezone(LOCAL).date()-timedelta(days=3)].copy()
            diagnostics['anchor_event_row'] = diagnostics.calendar_event_row
            mapping = event_keys_for_anchors(run_dir, diagnostics, mapping=True)
            eligible_keys = set(result['eligible_anchor_event_keys'])
            result['event_decisions'] = {mapping[int(row['anchor_event_row'])]:
                'eligible_anchor' if mapping[int(row['anchor_event_row'])] in eligible_keys
                else row['population_reason'] if row['population_reason'] != 'candidate'
                else 'not_in_frozen_predictor_population' for row in diagnostics.to_dict('records')}
            from collections import Counter
            result['population_reason_counts'] = dict(Counter(result['event_decisions'].values()))
    atomic_json(run_dir/'prospective_receipt.json', result)
    return result


def stage_callbacks():
    return dict(zip(STAGES, [source_stage, weather_stage, feature_stage, prediction_stage, prospective_stage]))


def artifacts(run_dir):
    return {str(path.relative_to(run_dir)): digest(path) for path in run_dir.rglob('*')
            if path.is_file() and path.name != 'run.json' and not path.name.endswith('.tmp')}


def publish_success(base, run_dir, state):
    """Idempotent publication; an older resumed run never replaces a newer one."""
    pointer = base/'last_success.json'
    latest = read(pointer) if pointer.exists() else None
    if latest and latest['run_id'] != state['run_id'] and datetime.fromisoformat(
            latest['finished_at_utc']) > datetime.fromisoformat(state['finished_at_utc']):
        return
    atomic_json(pointer, {'run_id': state['run_id'],
        'finished_at_utc': state['finished_at_utc'], 'run_manifest_sha256': digest(run_dir/'run.json'),
        'scored_services': state['stages']['predictions']['receipt'].get('scored_services', 0),
        'prospectively_logged': state['stages']['prospective']['receipt'].get('logged_rows', 0)})
    atomic_json(base/'last_attempt.json', {'run_id': state['run_id'], 'status': 'succeeded'})


def run(*, resume=None, callbacks=None, base=None, wait_until=None):
    base = private(base or BASE)
    callbacks = callbacks or stage_callbacks()
    with pipeline_lock(base):
        if resume:
            if not re.fullmatch(r'[A-Za-z0-9_-]+', resume):
                raise ValueError('Invalid run ID')
            run_dir = base/'runs'/resume
            state = read(run_dir/'run.json')
            for relative, expected in state.get('artifact_hashes', {}).items():
                if digest(run_dir/relative) != expected:
                    raise ValueError('Completed-stage artifact changed; resume refused')
            if state['status'] == 'succeeded':
                publish_success(base, run_dir, state)
                return state
            state['attempts'] += 1
        else:
            run_id = utcnow().strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:8]
            run_dir = base/'runs'/run_id
            state = {'version': 1, 'run_id': run_id, 'started_at_utc': utcnow().isoformat(),
                'status': 'running', 'attempts': 1, 'stages': {}, 'artifact_hashes': {}}
        atomic_json(run_dir/'run.json', state)
        current = None
        try:
            for current in STAGES:
                if state['stages'].get(current, {}).get('status') == 'succeeded':
                    continue
                started = utcnow()
                state['status'] = 'running'
                state['stages'][current] = {'status': 'running', 'started_at_utc': started.isoformat()}
                atomic_json(run_dir/'run.json', state)
                if current == 'features' and wait_until is not None:
                    # The Calendar-only trigger can start source/weather work
                    # before a scheduled end, then derive only after that end.
                    target = datetime.fromisoformat(str(wait_until).replace('Z', '+00:00'))
                    if target.tzinfo is None or (target-utcnow()).total_seconds() > 180:
                        raise ValueError('Expected service end must be within three minutes')
                    # Reserve 45 seconds for scoring and durable commitment inside
                    # the existing five-minute gate. Never extend it after a stall.
                    atomic_json(run_dir/'collection_deadline.json',{
                        'feature_deadline_utc':(target+timedelta(minutes=4,seconds=15)).isoformat()})
                    while (target-utcnow()).total_seconds() > 0:
                        time.sleep(min(10, max(.05, (target-utcnow()).total_seconds())))
                result = callbacks[current](run_dir)
                state['stages'][current] = {'status': 'succeeded', 'started_at_utc': started.isoformat(),
                    'finished_at_utc': utcnow().isoformat(), 'receipt': result}
                state['artifact_hashes'] = artifacts(run_dir)
                atomic_json(run_dir/'run.json', state)
                print(json.dumps({'run_id': state['run_id'], 'completed_stage': current}), flush=True)
            state['status'] = 'succeeded'
            state['finished_at_utc'] = utcnow().isoformat()
            atomic_json(run_dir/'run.json', state)
            publish_success(base, run_dir, state)
            return state
        except (Exception, SystemExit) as error:
            state['status'] = 'failed'
            state['failed_stage'] = current
            state['finished_at_utc'] = utcnow().isoformat()
            state['error_type'] = type(error).__name__
            # Never put API bodies, source values or credentials in public output.
            state['stages'][current]['status'] = 'failed'
            state['artifact_hashes'] = artifacts(run_dir)
            atomic_json(run_dir/'run.json', state)
            atomic_json(base/'last_attempt.json', {'run_id': state['run_id'], 'status': 'failed',
                'failed_stage': current, 'error_type': type(error).__name__})
            print(json.dumps({'run_id': state['run_id'], 'status': 'failed', 'failed_stage': current,
                'error_type': type(error).__name__, 'last_success_preserved': True}), flush=True)
            raise


def status(base=None):
    base = private(base or BASE)
    result = {'last_success': read(base/'last_success.json') if (base/'last_success.json').exists() else None,
        'last_attempt': read(base/'last_attempt.json') if (base/'last_attempt.json').exists() else None,
        'prospective_logs': len(list((base/'prospective_logs').glob('*.json'))),
        'execution': 'local; Google source reads and temporary warehouse transformations'}
    if result['last_success']:
        last = result['last_success']
        if digest(base/'runs'/last['run_id']/'run.json') != last['run_manifest_sha256']:
            raise ValueError('Last successful manifest integrity changed')
        state = read(base/'runs'/last['run_id']/'run.json')
        for relative, expected in state['artifact_hashes'].items():
            if digest(base/'runs'/last['run_id']/relative) != expected:
                raise ValueError('Last successful artifact integrity changed')
    return result


def final_evaluation(*, repaired=False, cloud=False, october5=False, october10=False, recovery=False, refresh_callbacks=None):
    """After full cohort maturity, refresh source-derived labels and score once."""
    try:
        from scripts import cp2_model as model
        from scripts import freeze_callback_prospective as prospective
        from scripts import audit_callback_evidence as eligibility_audit
        from scripts.calendar_appointment_policy import policy_sha256
    except ModuleNotFoundError:
        import cp2_model as model
        import freeze_callback_prospective as prospective
        import audit_callback_evidence as eligibility_audit
        from calendar_appointment_policy import policy_sha256
    _, bundle = model.current_bundle()
    manifest, _ = prospective.load_bundle(bundle)
    if sum(bool(value) for value in (repaired,cloud,october5,october10,recovery)) > 1:
        raise ValueError('Select only one prospective cohort')
    protocol_path = (ROOT/'config/cp2_recovery_cohort.json' if recovery else
        ROOT/'config/cp2_october10_cohort.json' if october10 else
        ROOT/'config/cp2_october5_cohort.json' if october5 else
        ROOT/'config/cp2_cloud_cohort.json' if cloud else
        ROOT/'config/cp2_repaired_cohort.json' if repaired else None)
    contract = prospective.cohort_contract(bundle, manifest, protocol_path)
    if utcnow().astimezone(LOCAL).date() < datetime.fromisoformat(
            contract['earliest_final_evaluation_date']).date():
        raise ValueError('Future cohort 30-day outcomes are not complete yet')
    if contract['result_path'].exists():
        raise ValueError('One-time final future evaluation already recorded')
    # Hosted callers provide their durable stage callbacks. The same local run
    # state/recovery mechanism still owns refresh execution and its journal.
    state = run(callbacks=refresh_callbacks)
    if state.get('status') != 'succeeded':
        raise ValueError('Final evaluation requires a successful fresh source run')
    run_dir = BASE/'runs'/state['run_id']
    mature_input = run_dir/'features/mature_labels/dataset_input.json'
    source = read(run_dir/'source_receipt.json')
    features = read(run_dir/'feature_receipt.json')
    if source['complete_outcomes_through'] != features['complete_outcomes_through']:
        raise ValueError('Complete Calendar day watermarks differ')
    evidence = dict(source, feature_input_sha256=digest(mature_input),
        source_extraction_min_at_utc=source['earliest_extraction_at_utc'],
        source_extraction_max_at_utc=source['extracted_at_utc'])
    audit_path = run_dir/'eligibility_drift_private.json'
    audit_record = {'schema_version':1, 'checked_at_utc':utcnow().isoformat(),
        'source_run_id':state['run_id'], 'bundle_sha256':digest(bundle/'bundle.json'),
        'protocol_sha256':contract.get('protocol_sha256'),
        'mature_input_sha256':digest(mature_input),
        'calendar_snapshot_sha256':digest(run_dir/'calendar_private.json'),
        'appointment_review_policy_sha256':policy_sha256(),
        'accuracy_claim_ready':False}
    try:
        # Eligibility is audited against immutable receipts before creating
        # one-time label/evaluation files. New source exclusions cannot silently
        # redefine the already scored experiment population.
        required_artifacts = ['calendar_private.json',
            'features/mature_labels/dataset_input.json',
            'source_receipt.json', 'feature_receipt.json']
        artifact_hashes = {}
        for stored_path, stored_hash in state.get('artifact_hashes', {}).items():
            normalized = stored_path.replace('\\', '/')
            if normalized in artifact_hashes:
                raise ValueError('Duplicate normalized refresh artifact path')
            artifact_hashes[normalized] = stored_hash
        for relative in required_artifacts:
            if artifact_hashes.get(relative) != digest(run_dir/relative):
                raise ValueError('Final evaluation refresh artifact changed')
        entries = []
        ignored_other_bundle = 0
        for log_path in sorted((BASE/'prospective_logs').glob('*.json')):
            entry = read(log_path)
            if entry.get('record_sha256') != prospective.record_digest(entry):
                raise ValueError('Immutable prediction receipt changed')
            if entry.get('bundle_sha256') != audit_record['bundle_sha256']:
                ignored_other_bundle += 1
                continue
            collection_hash = entry.get('source_receipt', {}).get('collection_protocol_sha256')
            if (((october10 or recovery) and collection_hash != contract['receipt_collection_protocol_sha256'])
                    or (not (october10 or recovery) and collection_hash is not None)):
                continue
            if (entry.get('schema_version') != 2
                    or entry.get('source_receipt', {}).get('source') != prospective.SOURCE_NAME
                    or prospective.b.TARGET in entry.get('row', {})):
                raise ValueError('Source-linked predictor-only receipt required')
            import pandas as pd
            one = pd.DataFrame([entry['row']])
            one.anchor_date = pd.to_datetime(one.anchor_date)
            prospective.validate_prediction_times(one, manifest, entry['logged_at_utc'],
                collection_protocol=contract.get('collection_protocol'))
            entries.append(entry)
        calendar_inventory = read(run_dir/'calendar_private.json')
        current_events = calendar_inventory.get('records')
        if not isinstance(current_events, list):
            raise ValueError('Fresh Calendar inventory required for eligibility audit')
        candidates = prospective.b.load_dataset_input(mature_input).to_dict('records')
        drift = eligibility_audit.eligibility_drift(entries, candidates,
            bundle_sha256=audit_record['bundle_sha256'],
            cohort_start=contract['cohort_start'], cohort_end=contract['cohort_end'],
            current_events=current_events)
        audit_record.update(drift, ignored_other_bundle_receipts=ignored_other_bundle,
            status='rejected_eligibility_drift' if drift['changed_services'] else 'passed_eligibility_audit')
    except Exception as error:
        audit_record.update(status='rejected_invalid_evidence', error_type=type(error).__name__)
        audit_record['record_sha256'] = prospective.record_digest(audit_record)
        prospective.atomic_create_json(audit_path, audit_record)
        raise
    audit_record['record_sha256'] = prospective.record_digest(audit_record)
    prospective.atomic_create_json(audit_path, audit_record)
    if audit_record['changed_services']:
        raise IncompleteProspectiveCoverage(audit_record)
    path = run_dir/'prospective_labels_private.json'
    prepared = prospective.prepare_labels(bundle, mature_input, evidence, path,
        protocol_path=protocol_path)
    evaluated = prospective.evaluate(bundle, path, BASE/'prospective_logs',
        protocol_path=protocol_path)
    return {'cohort_anchors': prepared['complete_cohort_anchors'],
        'source_run_id': state['run_id'], 'evaluation_rows': evaluated['rows'],
        'eligibility_drift_services':audit_record['changed_services'],
        'eligibility_audit_sha256':digest(audit_path),
        'labels_path': str(path),
        'result_path': str(contract['result_path'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['run', 'resume', 'status', 'final-evaluation',
        'final-evaluation-repaired', 'final-evaluation-cloud'])
    parser.add_argument('--run-id')
    args = parser.parse_args()
    if args.mode == 'status':
        result = status()
    elif args.mode in {'final-evaluation', 'final-evaluation-repaired',
            'final-evaluation-cloud'}:
        result = final_evaluation(repaired=args.mode == 'final-evaluation-repaired',
            cloud=args.mode == 'final-evaluation-cloud')
    else:
        if args.mode == 'resume' and not args.run_id:
            parser.error('resume requires --run-id')
        try:
            state = run(resume=args.run_id if args.mode == 'resume' else None)
        except (Exception, SystemExit):
            raise SystemExit('Pipeline failed; inspect private run.json. Last successful publication remains available.') from None
        result = {'run_id': state['run_id'], 'status': state['status'],
                  'stages': {name: value['receipt'] for name, value in state['stages'].items()}}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
