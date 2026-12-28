# Return-visit ranking

Reviewing 254 of 1,270 services in descending score order reached **67 of the 108 recorded returns**. Reviewing the same number using the final-residential-service rule reached **56**. That is 11 additional returns in the review group, or about 10 percentage points more of all recorded returns.

## How the models compared

The assessment covered services from 1 May to 1 October 2026. Each service had a complete 30-day outcome window. Every method ranked the same services, and each review group contained the highest-ranked fifth.

| Method | Returns in the group | Share of all 108 returns | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 67 | 62.0% | 0.811 | 0.277 |
| Random forest | 67 | 62.0% | 0.788 | 0.219 |
| Final residential service rule | 56 | 51.9% | 0.728 | 0.194 |
| Random order, fixed seed | 23 | 21.3% | 0.502 | 0.088 |

The logistic model and the random forest tied at the 20% review workload. The logistic model had higher average precision across the ranked list and a higher ROC AUC. Its 13 inputs also allow a reviewer to trace each contribution to a score. The estimated 95% interval for the gain over the rule was about 2 to 17 percentage points at this workload.

## How a score is calculated

The [study script](../scripts/research_return_risk_20261103.py) selected the logistic configuration using validation average precision, then fitted it on 3,784 development and validation services through 31 March 2026. Sales in the assessment were excluded from fitting. The [saved model](../webapp/models/return_risk_v1.json) contains the parameters and the comparison table under `evaluation.compare`.

1. [features](../webapp/return_risk.py) derives 13 values from programme position, premise type, price, prior returns, time since the previous service and pest group.
2. `score_details` subtracts the fitted mean from each value, divides by the fitted scale and multiplies by its coefficient.
3. The intercept plus those contributions gives the log odds, `z`. The estimated probability is `1 / (1 + exp(-z))`. An illustrative `z` of −1 gives 26.9%, displayed as 27%.

The review position depends on the resulting score. A service can keep the same probability while its position changes as other services enter the list.

## What the result supports

The top group had an average predicted probability of 21.3%. Its observed return rate was 67 out of 254, or 26.4%. The 62.0% figure above uses a different denominator, all 108 recorded returns. It measures how many of those returns the group included.

The prototype can help order routine follow-up. A recorded return alone cannot establish entitlement to free treatment or prove that an earlier call would prevent a return. Nomobug has not adopted the system for daily work. The [prospective audit](CP2_NOVEMBER30_FINISH.md) explains why the project reports historical performance separately.

[Demo guide](CP2_DEMO_GUIDE.md) · [All three models](CP2_START_HERE.md) · [Scoring tests](../tests/test_return_risk.py)
