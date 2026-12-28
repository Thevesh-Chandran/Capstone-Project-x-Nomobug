# CP2 demonstration guide

This student prototype was developed with Nomobug's permission. The company has not adopted it for daily work.

Use the [Nomobug staff portal](https://cp2-portal-fav22krh7q-as.a.run.app/#overview) with an authorised Google account. Open it before presenting and check that Overview, Bookings & staffing and Model performance load. Keep the offline evidence open on the presentation laptop.

## Live walkthrough

1. **Start with Overview.** Explain that the project brings together sales, appointments and payment records from Sheets and Calendar. BigQuery separates source snapshots, cleaned records and checked reporting views. The dashboard shows recorded business activity. For example, sales reflect recorded package amounts and appointments reflect Calendar bookings.
2. **Open Bookings & staffing.** Show the two-week booking estimate, next-week appointment hours, staffing window and hours to keep open. Change the week range in the team chart so the audience can see the filter work. Explain that forecast error is measured in bookings or hours and that the staffing figures support capacity planning.
3. **Show one aggregate map or report.** In Sales & pest maps, use the sales density layer at district scale. Mention that records without usable coordinates still contribute to the relevant reporting totals. Use aggregate views for shared demonstrations and recordings. Keep customer details, exact locations and individual balances off screen.
4. **Open Model performance.** Show the historical comparison at a fixed review workload. On 1,270 services with 108 recorded pest-related returns, reviewing the highest-scored fifth reached 62% of returns compared with 52% for the programme rule. The score had ROC AUC 0.81. The ranking can guide the order of calls while keeping all customers eligible for routine follow-up.
5. **End with the coverage check.** On 30 November all four prospective audits identified incomplete prediction coverage. The exploratory 97-service subset had three recorded warranty signals. The challenger ranked two in its top 20 and all three models missed all three at their preset alert thresholds. Use the historical holdout as the reported model result and keep this subset separate. [Prospective closeout record](CP2_NOVEMBER30_FINISH.md)

## Offline walkthrough

If Wi-Fi or sign-in blocks the live walkthrough, use the saved aggregate screenshots and historical model charts. These files open directly from the project folder without a cloud connection. Call screenshots a saved demonstration and give the historical period for the model results.

| Explain | Open locally |
| --- | --- |
| What staff see and how they navigate | [Overview screenshot](../project_guide/readme/overview.jpg) |
| How bookings and appointment hours inform planning | [Bookings comparison](../webapp/static/model-booking.png) and [Appointment-hours comparison](../webapp/static/model-hours.png) |
| How recorded sales are distributed geographically | [Aggregate sales map screenshot](../project_guide/readme/sales-maps.jpg) |
| What the return-risk assessment found | [Historical ranking chart](../project_guide/readme/return-ranking.png) |

## Explanations for the evaluation panel

- **Model comparison.** The historical logistic ranking reached 62% of recorded returns at a 20% review workload against 52% for the programme rule. The unrounded historical planning assessments recorded 12.76 versus 20.73 bookings MAE and 8.97 versus 11.77 appointment-hours MAE. Live reliability requires a complete prospective evaluation. [Planning assessment](CP2_MODEL_SEARCH_20261021.md)
- **Prediction target.** A recorded pest-related return within 30 days of the service. The source is linked Calendar activity. The effect of earlier contact on customer outcomes would require a separate intervention study.
- **Data checks.** The daily reporting job checks the candidate before publication. The independent 2 December reconciliation passed 16 checks against its identified published release. Evidence then refreshes the viewer separately. [Reporting verification and coverage](CP2_CURRENT_SYSTEM.md)
