# Nomobug interface

The staff portal uses HTML, CSS and plain JavaScript. Python serves the pages and supplies authorised data. Evidence generates the embedded reports from Markdown, SQL and Svelte. Each view has a distinct job.

| View | Design and interaction | Source |
| --- | --- | --- |
| Navigation | Groups daily work, reports and system tools. On small screens the same links scroll horizontally. | [Shell](static/shell.js) · [Layout](static/index.html) |
| Overview and reports | Aggregate totals lead into interactive charts. The date range controls the charts that display it. | [Overview](../dashboard/pages/index.md) · [Report pages](../dashboard/pages/) |
| Service follow-up | Read the due label and risk estimate together. An amber mark highlights calls due now. Expand the calculation or open a log beside its service. | [Call list](static/stages.js) · [Score](return_risk.py) |
| Payment reminders | Four filters show counts. Open records with missing or changed details have an amber marker. Review opens the selected record without leaving the queue. | [Payment queue](static/workspace.js) |
| Customer search | Filter by customer or sale, then expand a row to inspect purchases. Summary figures cover all matching groups. | [Directory](static/app.js) |
| Bookings and staffing | Separate the calendar for individual appointments from the weekly workload and demand forecasts. | [Calendar](static/booking.js) · [Staffing](../dashboard/pages/bookings.md) |
| Model performance | Switch metrics to compare approaches on the same historical test. Keep the order of the methods stable and show the metric interpretation under the bars. | [Model panels](static/stages.js) · [Evidence](analytics.py) |
| System and access | Check the snapshot date for each source. Only authorised administrators manage access. | [Portal](static/app.js) · [Access checks](access.py) |

## Visual conventions

The [stylesheet](static/style.css) uses light surfaces, indigo selection states, tabular figures and labelled status badges. Colour supports a visible label. Icons are decorative when the adjacent text already names the action. The call list, payment queue and model comparisons adapt to their available width.

## Before sharing a screen

Use the overview, aggregate maps and historical model results. Keep names, property locations, balances and the access list out of public demonstrations. For a private test, use sample records and check the controls at laptop and phone widths. The [demo guide](../planning/CP2_DEMO_GUIDE.md) includes offline views.
