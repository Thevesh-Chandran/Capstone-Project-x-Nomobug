# Model guide

The portal uses separate models to prioritise follow-up and estimate workload. The October experiment tested a separate classifier. Its prospective audit matters when assessing the limits of the evidence.

| Decision | Method | Historical assessment |
| --- | --- | --- |
| Which services to review first | Logistic regression with 13 inputs | 67 of 108 recorded returns in the highest-scored fifth, compared with 56 for the programme rule |
| How many booking entries to expect over two weeks | Extra Trees with 36 inputs | Mean absolute error of 12.76 entries, compared with 20.73 for the baseline |
| How many appointment hours to expect next week | Ridge regression with 32 inputs | Mean absolute error of 8.97 hours, compared with 11.77 for the baseline |

## Return ranking

The [study](../scripts/research_return_risk_20261103.py) selected the feature set and regularisation using validation average precision. The [saved model](../webapp/models/return_risk_v1.json) records the training means, scales, coefficients and intercept. The portal uses those values in [score_details](../webapp/return_risk.py). The [ranking comparison](CP2_PRESENTATION_STORY_20261103.md) explains the test population, calculation and uncertainty.

## Booking and workload forecasts

The [forecast study](CP2_MODEL_SEARCH_20261021.md) assessed two-week counts on 13 overlapping forecast windows and next-week hours on 14 forecast dates. The [planning engine](../scripts/planning_engine.py) calculates the estimates. The [planning notebook](../notebooks/06_Weekly_Planning_Models.ipynb) provides the recorded assessments. Booked hours measure scheduled appointment time. Staffing decisions also depend on team availability and forecast error.

## Original October experiment

The [v5 comparison](CP2_CORRECTED_MODEL_CANDIDATES_V5.md) and [configuration pointer](../config/cp2_model_current.json) describe the frozen Extra Trees classifier. The [first-service study](validation/CP2_FIRST_SERVICE_CHALLENGER.md) and [37-contract review](CP2_BROAD_MODEL_REVIEW.md) document further candidates. The October refit used 5,695 mature service records. Replaying these training scores checks reproducibility.

The [30 November audit](CP2_NOVEMBER30_FINISH.md) found incomplete prediction coverage in all four cohorts. The recovery subset contained 97 services and three recorded warranty signals. Keep those exploratory results separate from the historical comparison above.

[Configuration map](../config/README.md) · [Model commands](../scripts/README.md) · [Experiment records](archive/README.md) · [Documentation index](README.md)
