---
title: Overview
sidebar_position: 1
---

```sql forecast_dates
select
  max(case when forecast_id = 'booking_entries_h2' then
    'Bookings ' || strftime(period_start, '%-d %b') || ' – ' || strftime(period_end - interval 1 day, '%-d %b %Y') end) as booking_dates,
  max(case when forecast_id = 'booked_hours_h1' then
    case when period_end <= current_date then 'Past staffing plan ' else 'Staffing ' end ||
    strftime(period_start, '%-d %b') || ' – ' || strftime(period_end - interval 1 day, '%-d %b %Y') end) as staff_dates
from nomobug.forecast
```

```sql headline
select * from nomobug.headline
```

```sql sales_monthly
select * from nomobug.sales_monthly
where month >= date_trunc('month', current_date - interval 12 month)
  and month < date_trunc('month', current_date)
order by month
```

```sql months_all
select * from nomobug.sales_monthly where month < date_trunc('month', current_date) order by month
```

```sql sales_period
select * from ${months_all} where month between '${inputs.period.start}' and '${inputs.period.end}' order by month
```

```sql sales_kpi
select
  sum(case when month >= date_trunc('month', current_date - interval 12 month) and month < date_trunc('month', current_date) then sales_rm end) as last_12m_rm,
  sum(case when month >= date_trunc('month', current_date - interval 24 month) and month < date_trunc('month', current_date - interval 12 month) then sales_rm end) as prior_12m_rm
from nomobug.sales_monthly
```

```sql sales_kpi2
select m.month, m.sales_rm, k.last_12m_rm, k.last_12m_rm / nullif(k.prior_12m_rm, 0) - 1 as vs_prior
from ${sales_monthly} m cross join ${sales_kpi} k
order by m.month
```

```sql backtest
select period_start, actual_bookings from nomobug.backtest
where period_start between '${inputs.period.start}' and '${inputs.period.end}' order by period_start
```

```sql top_areas
select regexp_replace(coalesce(nullif(split_part(district, ' / ', 2), ''), district), '^W\.P\. ', '') as area,
       sum(sales_rm) as sales_rm, sum(sales) as sales
from nomobug.sales_detail where district <> 'Unassigned' and month between '${inputs.period.start}' and '${inputs.period.end}'
group by 1 order by 2 desc limit 6
```

```sql pest_top
select pest as pest_group, sum(sales_rm) as sales_rm from nomobug.sales_detail
where pest <> 'Unspecified' and month between '${inputs.period.start}' and '${inputs.period.end}'
group by 1 order by 2 desc limit 6
```

<div class="overview-toolbar">
  <div class="hero">
    <h1>Business performance</h1>
    <span class="chip">Data as of <Value data={headline} column=as_of fmt="d mmm yyyy"/></span>
    <div class="forecast-dates"><span class="chip"><Value data={forecast_dates} column=booking_dates/></span> <span class="chip"><Value data={forecast_dates} column=staff_dates/></span></div>
  </div>

  <div class="card filters">
    <DateRange name=period data={months_all} dates=month end={new Date()} defaultValue="Last 12 Months" title="Chart dates"/>
  </div>
</div>

<div class="kpis">
  <BigValue data={sales_kpi2} value=last_12m_rm title="Sales, last 12 months" fmt='"RM"#,##0' comparison=vs_prior comparisonFmt=pct0 comparisonTitle="vs previous 12 months" sparkline=month sparklineType=bar sparklineColor="#356E65"/>
  <BigValue data={headline} value=bookings_next_2_weeks title="Two-week booking forecast" fmt="#,##0"/>
  <BigValue data={headline} value=customers_to_call title="Services in the first call group"/>
  <BigValue data={headline} value=staff_hours_next_week title="Weekly staffing plan (hours)" fmt="#,##0"/>
</div>

<details class="metric-guide">
  <summary>Sources and headline calculations</summary>
  <dl>
    <div><dt>Data flow</dt><dd>Google Sheets and Calendar feed BigQuery. The reporting job prepares the data and model outputs. Evidence charts read those tables.</dd></div>
    <div><dt>Recorded sales</dt><dd>Package prices summed over 12 completed months. Year-on-year change = current total ÷ prior total − 1.</dd></div>
    <div><dt>Bookings and staffing</dt><dd>Calendar feeds separate two-week booking and one-week hours forecasts. Staff hours add typical historical error to the hours forecast.</dd></div>
    <div><dt>Service follow-up</dt><dd>Up to 10 recent services in the first call group, ranked by estimated 30-day return risk.</dd></div>
  </dl>
</details>

<div class="row2 overview-charts">
  <div class="card">
    <h3>Sales by month</h3>

    <BarChart data={sales_period} x=month y=sales_rm yFmt='"RM"#,##0' xFmt="mmm" colorPalette={['#465cbc']} chartAreaHeight=255 labels=false/>
  </div>
  <div class="card">
    <h3>Top sales areas</h3>

    <DataTable data={top_areas} rowShading=false>
      <Column id=area title="Area"/>
      <Column id=sales_rm title="Sales" fmt='"RM"#,##0' contentType=bar barColor="#dfe6fa"/>
      <Column id=sales title="Purchases"/>
    </DataTable>
  </div>
</div>

<div class="row2 overview-charts">
  <div class="card">
    <h3>Bookings every 2 weeks</h3>

    <AreaChart data={backtest} x=period_start y=actual_bookings xFmt="d mmm" yMin=0 colorPalette={['#397b79']} chartAreaHeight=235 fillOpacity=0.15/>
  </div>
  <div class="card">
    <h3>Sales by pest group</h3>

    <DataTable data={pest_top} rowShading=false>
      <Column id=pest_group title="Pest group"/>
      <Column id=sales_rm title="Sales" fmt='"RM"#,##0' contentType=bar barColor="#d8ece9"/>
    </DataTable>
  </div>
</div>

<Details title="Definitions and coverage">

Hours to plan include the appointment-hour forecast plus an allowance equal to historical mean absolute error. This is a planning allowance, not a measured confidence interval.

Area totals cover records with a known district for the selected period.

</Details>
