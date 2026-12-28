<div align="center">

# Nomobug

**Pest-control analytics and service planning**

A Sunway University capstone prototype built with Nomobug’s permission. It brings sales, appointments and payments together for weekly planning and service follow-up. Nomobug has not adopted it for daily operations.

[**Explore the workspace**](#the-workspace) · [**See the model results**](#prediction-models) · [**Open the notebooks**](notebooks/00_Project_Overview.ipynb) · [**View the architecture**](#how-it-works)

</div>

[![Nomobug bookings and staffing screen showing aggregate demand, a weekly staffing plan and workload charts](project_guide/readme/bookings-staffing.jpg)](project_guide/readme/bookings-staffing.jpg)

*Bookings and staffing in the deployed workspace, captured 2 December 2026. [Open the staff portal](https://cp2-portal-fav22krh7q-as.a.run.app/) with an authorised Google account.*

## The workspace

**From the daily overview, open the task you need.** Staff can review service history, prepare payment reminders, plan bookings and record follow-up outcomes.

[![Nomobug overview with shortcuts for service follow-up, reminders, the team calendar, weekly staffing and customer search](project_guide/readme/overview.jpg)](project_guide/readme/overview.jpg)

**Explore where sales are concentrated.** The map shows aggregate sales density across the service area. District and location coverage are tracked separately.

[![Sales density heatmap with labelled districts around Kuala Lumpur](project_guide/readme/sales-maps.jpg)](project_guide/readme/sales-maps.jpg)

*Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Geocoding by [Geoapify](https://www.geoapify.com/).*

## Prediction models

| Return-visit ranking | Two-week bookings | Next-week appointment hours |
| :--- | :--- | :--- |
| **62% of recorded returns reached** by reviewing the highest-scored fifth, versus **52%** for a simple rule | **12.76 bookings** mean absolute error, versus **20.73** for the baseline | **8.97 hours** mean absolute error, versus **11.77** for the baseline |
| Logistic regression · 1,270 historical services and 108 recorded returns | Extra Trees · 13 historical forecast dates with overlapping windows | Ridge regression · 14 historical forecast dates |

![Historical return-risk ranking comparison: logistic regression 62%, final-residential-service rule 52%, random order 21%](project_guide/readme/return-ranking.png)

The return score ranks the chance of a **recorded pest-related return within 30 days**. The top-fifth comparison uses the same review workload for each method. Staff continue routine follow-up for every customer. The ranking had a historical ROC AUC of **0.81** (95% interval **0.77–0.85**).

<details>
<summary><strong>See the two forecast comparisons</strong></summary>

| Two-week bookings | Next-week appointment hours |
| --- | --- |
| [![Historical booking forecasts, actual bookings and the baseline](webapp/static/model-booking.png)](webapp/static/model-booking.png) | [![Historical appointment-hour forecasts, actual hours and the baseline](webapp/static/model-hours.png)](webapp/static/model-hours.png) |

</details>

<details>
<summary><strong>Read the evaluation limits and older holdout result</strong></summary>

- The 30 November prospective audit found incomplete coverage in all four cohorts. In the exploratory 97-service recovery subset, the challenger ranked two of three recorded warranty signals in its top 20. All three tested models missed the three signals at their preset alert thresholds.
- The original frozen ExtraTrees classifier reached 94% historical accuracy on 100 services with five recorded returns. The no-return baseline reached 95% and found zero returns.
- The selected ranking undercounted total returns by about 17% in the historical assessment. The forecast comparisons measure historical error in bookings and hours. Live performance and any effect of contacting customers require separate evidence.

</details>

[Ranking evidence](planning/CP2_PRESENTATION_STORY_20261103.md) · [Forecast comparisons](planning/CP2_MODEL_SEARCH_20261021.md) · [Prospective audit](planning/CP2_NOVEMBER30_FINISH.md) · [Model guide](project_guide/models/index.html)

## How it works

```mermaid
flowchart TD
    S["Google Sheets · Google Calendar"] --> B["Bronze · fixed source snapshots"]
    B --> T["Silver · cleaning and record linkage"]
    T --> Q["dbt tests and independent reconciliation"]
    Q --> G["Gold · approved reporting views"]
    G --> D["Evidence.dev reports"]
    T --> P["Model estimates and evaluation records"]
    D --> W["Protected Nomobug workspace"]
    P --> W
```

Cloud Run hosts the site and runs scheduled jobs. Reporting refreshes at **06:00 Malaysia time**, followed by the dashboard at **06:45**. The workspace and reports use Google IAP for staff access. See the [system record](planning/CP2_CURRENT_SYSTEM.md) and [business measure definitions](BUSINESS_ANALYTICS.md) for source coverage, release checks and metric definitions.

## Explore the analysis

Start with [Notebook 00](notebooks/00_Project_Overview.ipynb). The saved notebooks replay dated project evidence.

| Follow the analysis | Open |
| --- | --- |
| From source records to an analysis dataset | [01 · Data sources](notebooks/01_Data_Sources.ipynb) · [02 · Cleaning](notebooks/02_Data_Cleaning.ipynb) · [03 · Outcomes and partitions](notebooks/03_Outcome_Labels_and_Partitions.ipynb) |
| From predictors to evaluation | [04 · Predictors](notebooks/04_Predictors.ipynb) · [05 · Return model](notebooks/05_Pest_Return_Model.ipynb) · [06 · Weekly planning](notebooks/06_Weekly_Planning_Models.ipynb) |
| Compare alternatives | [07 · Experiments](notebooks/07_Model_Experiments.ipynb) · [08 · Calibration](notebooks/08_Probability_Calibration.ipynb) · [09 · Repeat purchases](notebooks/09_Programme_End_Purchase.ipynb) · [10 · Commercial quotations](notebooks/10_Commercial_Quote_Model.ipynb) |

## Follow a result through the code

| Start with | Calculation or source | Where it appears |
| --- | --- | --- |
| Return risk | [Historical comparison](scripts/research_return_risk_20261103.py) · [Scoring](webapp/return_risk.py) | [Service follow-up and model comparisons](webapp/static/stages.js) |
| Bookings and hours | [Planning engine](scripts/planning_engine.py) · [Weekly job](scripts/cp2_planning_job.py) | [Staffing dashboard](dashboard/pages/bookings.md) · [Team calendar](webapp/static/booking.js) |
| Sales and payments | [Reporting tables](dbt/models/gold/) · [Dashboard sources](dashboard/sources/nomobug/) | [Sales](dashboard/pages/sales-and-areas.md) · [Payment reminders](webapp/static/workspace.js) |
| Website design | [Interface guide](webapp/DESIGN.md) · [Page layout](webapp/static/index.html) | [Styles](webapp/static/style.css) · [Navigation](webapp/static/shell.js) |

[Demo guide](planning/CP2_DEMO_GUIDE.md) · [System and data flow](planning/CP2_CURRENT_SYSTEM.md) · [Documentation by topic](planning/README.md)

## Repository map

| Area | Where to look |
| --- | --- |
| Staff UI and aggregate reports | [`webapp/`](webapp/) · [`dashboard/`](dashboard/) |
| Warehouse and data workflows | [`dbt/`](dbt/) · [`scripts/`](scripts/) · [Warehouse catalogue](planning/CP2_WAREHOUSE_RELEASE_CATALOGUE.md) |
| Model specifications and operating notes | [`config/`](config/) · [`planning/`](planning/) |
| Deployment and checks | [`deploy/`](deploy/) · [`infra/`](infra/) · [`tests/`](tests/) |

[Full folder and script guide](project_guide/Project_Structure.md) · [Searchable file guide](FILE_GUIDE.html) · [Notebook guide](notebooks/README.md)

<details>
<summary><strong>Local development and checks</strong></summary>

Create a virtual environment, activate it, then install the CI dependencies and run the checks from the project root:

```bash
python -m venv .venv
python -m pip install -r deploy/requirements-ci.txt
python -m pytest tests -q
node tests/workspace_ui.cjs
node tests/booking_calendar_ui.cjs
```

From `dashboard/`, use `npm ci`, `npm run sources` and `npm run dev`. Loading sources requires authorised BigQuery access. Use [`.env.example`](.env.example) for configuration. Runtime exports and credentials stay in the private workspace.

</details>
