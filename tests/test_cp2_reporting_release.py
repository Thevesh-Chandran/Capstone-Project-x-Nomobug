"""Release safety checks without live Google calls."""
from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from scripts import cp2_reporting_release as release
from scripts.operational_bronze_core import SNAPSHOT_LIMIT


def test_snapshot_retention_counts_exact_source_not_payment_sidecars():
    existing = [f"payments_{n:064x}" for n in range(32)]
    existing += [f"payments_date_serials_{n:064x}" for n in range(32)]
    client = SimpleNamespace(
        get_dataset=lambda _: SimpleNamespace(location=release.LOCATION, default_table_expiration_ms=None),
        list_tables=lambda _: [SimpleNamespace(table_id=name) for name in existing])
    item = {"prefix": "payments", "table_name": "payments_" + "f" * 64}
    release.snapshot_preflight(client, [item])
    existing.extend(f"payments_{n:064x}" for n in range(32, SNAPSHOT_LIMIT))
    with pytest.raises(ValueError, match="Snapshot retention review required for payments"):
        release.snapshot_preflight(client, [item])
    release.snapshot_preflight(client, [{"prefix": "payments", "table_name": existing[0]}])


def test_management_privacy_gate_accepts_aggregates_and_rejects_nested_contacts():
    from google.cloud import bigquery
    fields = [bigquery.SchemaField("billing_arrangement", "STRING"),
              bigquery.SchemaField("positive_recorded_remaining_balance_rm", "NUMERIC")]
    client = SimpleNamespace(get_table=lambda name: SimpleNamespace(schema=fields))
    inventory = [("gold", "dashboard_recurring_payment_quality", "candidate_gold")]
    release.verify_management_privacy(client, inventory)
    fields.append(bigquery.SchemaField("detail", "RECORD", fields=[
        bigquery.SchemaField("customer_email", "STRING")]))
    with pytest.raises(ValueError, match="Private field"):
        release.verify_management_privacy(client, inventory)


def test_management_privacy_gate_rejects_individual_sale_identifiers():
    from google.cloud import bigquery
    client = SimpleNamespace(get_table=lambda name: SimpleNamespace(schema=[
        bigquery.SchemaField("sales_record_id", "STRING")]))
    with pytest.raises(ValueError, match="Private field"):
        release.verify_management_privacy(client, [("gold", "dashboard_service_monthly", "candidate_gold")])


def test_manifest_pins_every_approved_source_and_payment_sidecar():
    sheets = {tab: {"table_name": f"{tab.lower().replace(' ', '_')}_{'a' * 64}",
                     "metadata": {"extracted_at": "2026-09-28T00:00:00+00:00"}}
              for tab in release.TAB_VARS | {"2026": "prospects_snapshot_id"}}
    calendar = {"table_name": "calendar_events_" + "b" * 64,
                "metadata": {"extracted_at": "2026-09-28T00:00:00+00:00"}}
    serials = {"table_name": "payments_date_serials_" + "c" * 64,
               "extracted_at": "2026-09-28T00:01:00+00:00"}
    manifest = release.public_manifest("20260928000000abcdef", sheets, calendar, serials)
    manifest["derived_quality_tables"] = {"calendar_geocodes": "calendar_event_geocodes_for_" + "b" * 64}
    variables = release.dbt_variables(manifest)
    assert variables["payments_snapshot_table"] == sheets["PAYMENTS"]["table_name"]
    assert variables["payments_date_serials_snapshot_table"] == serials["table_name"]
    assert variables["release_schema_prefix"] == "cp2r_20260928000000abcdef_"
    del sheets["WARRANTY CLAIM"]
    with pytest.raises(ValueError, match="Incomplete"):
        release.public_manifest("20260928000000abcdef", sheets, calendar, serials)


def test_future_bookings_use_separate_snapshot_without_changing_outcome_window(monkeypatch):
    from scripts import load_calendar_bronze as calendar
    observed = {}
    targets = [{"id": str(n), "summary": f"Team {n}"} for n in range(6)]
    monkeypatch.setattr(calendar, "_targets", lambda path: targets)
    def fetch(approved, start, end):
        observed.update(start=start, end=end, targets=approved)
        return []
    monkeypatch.setattr(calendar, "_fetch", fetch)
    item = release.upcoming_snapshot()
    assert (observed["end"] - observed["start"]).days == 29
    assert observed["targets"] == targets
    assert item["table_name"].startswith("planned_calendar_")
    assert item["prefix"] == "planned_calendar"
    assert item["metadata"]["purpose"] == "reporting_future_bookings_not_model_outcomes"
    assert "complete_outcomes_through" not in item["metadata"]


@dataclass
class FakeView:
    table_type: str = "VIEW"
    view_query: str = "SELECT 1 AS old_value"
    description: str = "old"


class FailingClient:
    def __init__(self):
        self.tables = {"p.silver.a": FakeView(), "p.gold.b": FakeView()}
        self.updates = 0

    def get_table(self, identifier):
        import copy
        return copy.copy(self.tables[identifier])

    def update_table(self, table, fields):
        self.updates += 1
        if self.updates == 2:
            raise RuntimeError("Injected second-view update failure")
        # A real Table has full_id; this fake locates the one matching its SQL.
        key = "p.silver.a" if "silver.a" in table.view_query or self.updates == 3 else "p.gold.b"
        self.tables[key] = table


def test_partial_promotion_restores_prior_view(monkeypatch, tmp_path):
    client = FailingClient()
    monkeypatch.setattr(release, "PROJECT", "p")
    inventory = [("silver", "a", "cp2r_1_silver"), ("gold", "b", "cp2r_1_gold")]
    monkeypatch.setattr(release, "safe_json", lambda path, value: None)
    monkeypatch.setattr(release, "persist_view_backups", lambda client, run_id, value: None)
    with pytest.raises(RuntimeError, match="Injected"):
        release.promote(client, inventory, tmp_path)
    assert client.tables["p.silver.a"].view_query == "SELECT 1 AS old_value"
    assert client.tables["p.gold.b"].view_query == "SELECT 1 AS old_value"


def test_source_exit_is_audited_as_failed_without_promotion(monkeypatch, tmp_path):
    statuses = []

    class Client:
        def close(self):
            pass

    monkeypatch.setenv("NOMOBUG_BQ_UPLOAD_APPROVED", "yes")
    monkeypatch.setattr(release, "ROOT", tmp_path)
    monkeypatch.setattr(release.bigquery, "Client", lambda **kwargs: Client())
    monkeypatch.setattr(release, "ensure_audit", lambda client: None)
    monkeypatch.setattr(release, "audit", lambda client, run_id, status, *args: statuses.append(status))
    monkeypatch.setattr(release.cp2_pipeline, "source_stage",
                        lambda run_dir: (_ for _ in ()).throw(SystemExit("Missing token")))
    with pytest.raises(SystemExit, match="Missing token"):
        release.run()
    assert statuses == ["STARTED", "FAILED"]


def test_collector_receives_candidate_reads_before_promotion(monkeypatch):
    monkeypatch.setattr(release, "PROJECT", "p")
    monkeypatch.setattr(release, "COLLECTOR_PRINCIPAL", "collector@p.iam.gserviceaccount.com")
    prefix = "cp2r_20261001000000abcdef_"

    class Dataset:
        location = release.LOCATION
        def __init__(self):
            self.access_entries = []

    class Client:
        def __init__(self):
            self.datasets = {f"p.{prefix}{schema}": Dataset()
                             for schema in ("silver", "gold")}
            self.updated = []
        def get_dataset(self, identifier):
            return self.datasets[identifier]
        def update_dataset(self, dataset, fields):
            assert fields == ["access_entries"]
            self.updated.append(dataset)

    client = Client()
    release.grant_collector_candidate_reader(client, prefix)
    assert len(client.updated) == 2
    for dataset in client.datasets.values():
        assert [(entry.role, entry.entity_id) for entry in dataset.access_entries] == [
            ("READER", "collector@p.iam.gserviceaccount.com")]
    release.grant_collector_candidate_reader(client, prefix)
    assert len(client.updated) == 2
    with pytest.raises(ValueError, match="Invalid candidate"):
        release.grant_collector_candidate_reader(client, "wrong_")


def test_reporting_release_rejects_warranty_review_seed_drift(monkeypatch):
    monkeypatch.setattr(release, "PROJECT", "p")
    prefix = "cp2r_20261001000000abcdef_"

    class Client:
        mismatches = 0

        def query(self, sql, job_config, location):
            assert f"`p.{prefix}gold.calendar_warranty_review_overrides`" in sql
            assert "`p.gold.calendar_warranty_review_overrides`" in sql
            assert "event_identity_hash" in sql
            assert job_config.maximum_bytes_billed == release.LIMIT
            assert location == release.LOCATION
            return self

        def result(self, timeout):
            return [{"mismatches": self.mismatches}]

    client = Client()
    release.verify_live_warranty_reviews(client, prefix)
    client.mismatches = 1
    with pytest.raises(ValueError, match="differ"):
        release.verify_live_warranty_reviews(client, prefix)


def test_failed_release_retains_diagnostics_without_compiled_sql(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(release, 'ROOT', tmp_path)
    path = tmp_path/'outputs/reporting_release/case/dbt_target/run_results.json'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({'results': [
        {'status': 'error', 'unique_id': 'test.case', 'message': 'invalid query',
         'compiled_code': 'PRIVATE_SOURCE_SQL', 'adapter_response': {'job_id': 'job'}},
        {'status': 'pass', 'unique_id': 'test.passed'}]}))
    summary = release.dbt_failure_summary('case')
    assert summary['failed_checks'] == 1
    assert summary['checks'][0]['job_id'] == 'job'
    assert 'PRIVATE_SOURCE_SQL' not in json.dumps(summary)
    path.write_text('{broken')
    assert release.dbt_failure_summary('case')['status'] == 'results_unreadable'
