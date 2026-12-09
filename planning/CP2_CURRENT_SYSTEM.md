# Current system and coverage

Reviewed 2 December 2026. Check Cloud Run and the workspace status page for current deployment and source freshness.

## Hosting and refresh

- Website: https://cp2-portal-fav22krh7q-as.a.run.app/
- Evidence dashboard: the same protected website at `/dashboard/`. Google IAP protects both the website and embedded reporting files.
- Home, the Nomobug logo and Overview open the same management overview. Follow-up counts and staffing figures use the published snapshot. Bookings and staffing shows the workload forecast and links staff to Google Calendar for appointment planning.
- Reporting: Cloud Run `cp2-reporting-daily`, scheduled at 06:00 Malaysia time. Candidate Silver/Gold releases are checked before stable views are published.
- Dashboard: `cp2-dashboard-refresh`, scheduled at 06:45. Build configuration: `dashboard/refresh/cloudbuild.yaml`; run `dashboard/publish.ps1` to refresh with the installed image. Rebuild and update the job image when changing dashboard source.
- Website build: `deploy/cloudbuild.portal-web.yaml` and `deploy/Dockerfile.web`.
- The standalone dashboard service was retired. Vercel and Looker links in dated handovers are legacy entries.

## Business coverage

On 25 November 2026 the district review reconciled 3,936 verified records and two exclusions. The reporting release applies Sales overrides by sale ID and address hash and Calendar overrides by calendar and event ID. The live business views and portal snapshot matched all 942 newly reviewed sales and all 2,994 reviewed appointments. Reporting coverage after publication was 2,596 of 2,599 sales and 8,365 of 8,365 appointments. The three unassigned sales remain in the sales totals. Reviewed district labels support district reporting without changing the point-based map and radius inputs.

The 1 December review compared all 2,994 reviewed appointments with their original and current Calendar snapshots. The stored review file now binds each district to a hash of the address evidence. The reporting job applies an override only while that evidence matches. The guarded preview reconciled to the live release `20261129220035432e94`, which had districts for 2,604 of 2,609 sales and 8,407 of 8,408 appointments.

| Question | Current surface | Meaning and limits |
|---|---|---|
| Sales and customers | Sales & customers | Package sales, customer segments and area comparisons; not profit or cash receipts |
| Prospect conversations | Sales & customers | First-reply records, open/closed annotations and marked-won counts; not unique people or an attributed conversion funnel |
| B2B inspections and conversion | Source validation only | B2B annotations are reconciled; a verified inspection/sale linkage is still needed before publishing a conversion funnel |
| Contract follow-up | Payments and website reminders | Recorded paid totals and balances; dates are reminder dates, not proof an instalment was paid |
| Refunds | Payments | Aggregate recorded refund amounts and review counts; no bank details and no bank-settlement inference |
| Operations | Bookings and staffing; booking calendar | Recorded bookings and capacity estimates; Calendar presence alone does not prove completion |
| Warranty and returns | Return visits and the model | Separate recorded warranty visits and pest returns; no automatic entitlement decision |
| Weather and geography | Maps & patterns | Recorded spatial/weather associations and coverage limits; no causal claims |
| Predictions | Model pages and operational actions | Historical assessment, current estimates and frozen future collection are separate evidence |
| Data quality | Status page and source coverage notes | Freshness, collection gaps and unresolved source facts remain visible |

## Model evidence

The current historical return-ranking assessment does not replace the original frozen 30-day experiment. AUC is ranking discrimination, not classification accuracy. A top-20% comparison is an evaluation benchmark, not a staffing restriction. Follow-up of every customer remains valid.

The 30 November reruns completed their source and eligibility audits. All four cohorts had incomplete coverage. The exploratory recovery analysis matched 97 services and three warranty signals. The challenger achieved ROC AUC 0.798 and ranked two signals in its top 20. All three models missed all three signals at their preset thresholds. The four evaluation schedules and the collection schedule were removed on 8 December after their work finished. See [the closeout record](CP2_NOVEMBER30_FINISH.md).

The 1 December collector revision reports an audited incomplete cohort as an evaluation outcome. Execution errors retain a failure status. The frozen model replay matched 5,695 saved scores within 3.89 × 10⁻¹⁶.

The 2 December replay reproduced the historical 1,270-service ranking. The logistic score reached 62.0% of recorded returns in the highest-scored fifth, compared with 51.9% for the programme rule. The original frozen bundle again reproduced all 5,695 saved scores within 3.34 × 10⁻¹⁶. Booking and appointment-hours errors recomputed from the published assessment rows were 12.76 bookings and 8.97 hours MAE. The incomplete prospective cohorts supply no basis for promoting a different model.

## Warehouse navigation

Use `gold` for reporting, `predictions` for published model results, `silver` for cleaned records, `bronze` for immutable source snapshots, `quality` for checks and `audit` for release receipts. `cp2r_*` datasets are release-specific implementations, not separate user dashboards.

Do not rename referenced release datasets or delete them using an old inventory. Current view dependencies, saved rollback definitions, frozen references and configuration must be inventoried first. See [the warehouse catalogue](CP2_WAREHOUSE_RELEASE_CATALOGUE.md). Use `scripts/inventory_reporting_releases.py` to refresh the read-only inventory. An unreferenced release is a review candidate, not automatic permission to erase historical evidence.

## Verification — 2 December closeout

- Reporting job and Evidence dashboard refresh succeeded on schedule. All 16 independent KPI checks passed against published run `20261201220025e72b29`.
- All 784 Python tests, both portal interaction checks, the dbt parse and the local static dashboard build passed.
- Signed-in checks opened the eight main portal routes, including the embedded overview dashboard. Model performance, the maps and the overview fit at 390 pixels.

## Verification — 6 November fixes

- Python: 776 existing tests passed; two new catalogue/cleanup safety checks passed.
- dbt: 183 checks passed against the published reporting release. The other 31 passed against the shared `analytics_ml` dataset using the same manifest variables with `release_schema_prefix` omitted. Reporting releases build Silver and Gold datasets, while model checks use the shared dataset.
- Independent KPI reconciliation: all 16 checks passed against the latest published release manifest (22 queries, about 11.3 MB processed in total).
- Warehouse catalogue: 54 release datasets; 40 referenced and retained, 14 review-only. No datasets deleted. Private dependency reasons and release manifest are under `outputs/project_audit/20261106_fixes/`.
- Refund records currently have no usable full dates in the aggregate source. They appear as “Date needs checking”; no year is invented and no amount is silently subtracted from sales.
- The historical B2B source annotations reconcile, but no verified prospect-to-sale conversion linkage exists. The gap remains explicit; a funnel would imply facts the sources do not establish.

Dashboard refresh `cp2-dashboard-refresh-6b92t` succeeded on 6 November at 14:49 UTC using build `2b530bfa-050e-4eba-92c7-b34fcfef61a5`. Live Chrome checks confirmed the default range of 1 November 2025–31 October 2026, populated prospect/refund tables and the separate historical/future explanation. The inspected pages logged no browser errors.

## Private Calendar transfer matching

The public paid-visit seed contains an empty transfer-hash column. Keep the complete production seed in Secret Manager and mount it as a file on the reporting job. Point `CP2_PRIVATE_PAID_VISIT_SEED` to that file. For local reporting, the same seed may be placed in the ignored `secrets/` folder. The Python reconciliation and dbt build use the same private seed when available. The hosted release stops before promotion if the file is missing.
