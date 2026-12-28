# Nomobug project documentation

[Hosted workspace](https://cp2-portal-fav22krh7q-as.a.run.app/#overview) · [Demo guide](CP2_DEMO_GUIDE.md) · [Model guide](CP2_START_HERE.md) · [Source code](../README.md)

This student capstone uses records shared with Nomobug's permission. The portal is a prototype. Nomobug has not adopted it for day-to-day operations.

## Find the right file

| Task | Start here | Implementation |
| --- | --- | --- |
| Trace a figure from source to dashboard | [System and refresh schedule](CP2_CURRENT_SYSTEM.md) | [Reporting pipeline](../scripts/cp2_reporting_release.py) · [Evidence dashboard](../dashboard/README.md) |
| Understand the data warehouse | [BigQuery guide](BIGQUERY_START_HERE.md) · [Release catalogue](CP2_WAREHOUSE_RELEASE_CATALOGUE.md) | [SQL models](../dbt/models/) · [SQL checks](../dbt/tests/) |
| Interpret sales, payments or visits | [Business measures](definitions/CP2_METRIC_DICTIONARY.md) · [Operations measures](definitions/CP2_OPERATIONS_METRIC_DICTIONARY.md) | [Reporting tables](../dbt/models/gold/) |
| Explain the return score | [Comparison on 1,270 services](CP2_PRESENTATION_STORY_20261103.md) | [Study](../scripts/research_return_risk_20261103.py) · [Portal calculation](../webapp/return_risk.py) |
| Explain the staffing figures | [Forecast comparison](CP2_MODEL_SEARCH_20261021.md) | [Planning engine](../scripts/planning_engine.py) · [Weekly planning notebook](../notebooks/06_Weekly_Planning_Models.ipynb) |
| Check the limits of the evaluation | [30 November audit](CP2_NOVEMBER30_FINISH.md) · [Earlier model comparison](CP2_CORRECTED_MODEL_CANDIDATES_V5.md) | [Model evidence](../notebooks/evidence/) |

## Supporting records

- [Definitions](definitions/) collects business rules, payment reconciliation and source limitations.
- [Validation](validation/) contains checks on source records, model comparisons and the project history.
- [Reporting specifications](reporting/) describe the earlier dashboard design. The [Evidence pages](../dashboard/pages/) contain the current charts.
- [Experiment records](archive/README.md) preserve earlier model and data preparation decisions used in the analysis.

The dated notes record what was known at each checkpoint. Some remain at their original paths because the report evidence register, configuration files or notebooks cite them. For today's data coverage, open **System status** in the signed-in workspace.

