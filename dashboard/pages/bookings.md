---
title: Bookings & staffing
sidebar_position: 3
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

```sql bookings
select * from nomobug.forecast where forecast_id = 'booking_entries_h2'
```

```sql hours
select * from nomobug.forecast where forecast_id = 'booked_hours_h1'
```

```sql staffing
select * replace (week_end - interval 1 day as week_end) from nomobug.staffing
```

```sql forecast
select * replace (period_end - interval 1 day as period_end) from nomobug.forecast
```

```sql team_weekly
select * replace (trim(case when team ilike 'REPLACEMENT%' then 'Replacement' else regexp_replace(regexp_replace(team, '^TEAM ', ''), ' *[(].*[)]', '') end) as team)
from nomobug.team_weekly
where team <> 'SALES TEAM' and week >= current_date - interval 26 week
order by week
```

```sql teams
select distinct team from ${team_weekly} order by 1
```

```sql team_view
select * from ${team_weekly}
where team in ${inputs.bk_team.value} and week >= current_date - (${inputs.bk_weeks} * 7)
order by week
```

```sql team_total
select team, sum(bookings) as bookings from ${team_view} group by 1 order by 2 desc
```

<div class="hero">
  <h1>Bookings & staffing</h1>
  <div class="forecast-dates"><span class="chip"><Value data={forecast_dates} column=booking_dates/></span> <span class="chip"><Value data={forecast_dates} column=staff_dates/></span></div>
</div>

<div class="kpis">
  <BigValue data={bookings} value=prediction title="Two-week booking forecast" fmt="#,##0"/>
  <BigValue data={hours} value=prediction title="Weekly appointment hours" fmt="#,##0"/>
  <BigValue data={staffing} value=suggested_staff_hours title="Planned staff hours" fmt="#,##0"/>
  <BigValue data={staffing} value=hours_to_keep_open title="Hours held open" fmt="#,##0"/>
</div>

<div class="booking-summary">
  <div class="card">
    <h3>Staffing window</h3>
    <p class="summary-value"><Value data={staffing} column=week_start fmt="d mmm"/> – <Value data={staffing} column=week_end fmt="d mmm"/></p>
    <p><Value data={staffing} column=already_booked_hours fmt="#,##0"/> hours were already booked when the forecast ran.</p>
    <a class="go" data-to="bookings" role="link" tabindex="0">Open booking calendar</a>
  </div>
  <div class="card">
    <h3>Two-week forecast</h3>
    <p class="summary-value"><Value data={bookings} column=likely_low fmt="#,##0"/> to <Value data={bookings} column=likely_high fmt="#,##0"/> bookings</p>
    <p><Value data={bookings} column=already_booked fmt="#,##0"/> already in the calendar.</p>
  </div>
  <div class="card">
    <h3>Staffing buffer</h3>
    <p class="summary-value"><Value data={staffing} column=buffer_hours fmt="#,##0"/> hours</p>
    <p>Typical error in the next-week hours forecast.</p>
  </div>
</div>

<details class="metric-guide">
  <summary>Forecast and staffing calculations</summary>
  <dl>
    <div><dt>Two-week bookings</dt><dd>Extra Trees uses calendar history, bookings already visible and past regional weather. The range is the forecast ± <Value data={bookings} column=typical_error fmt="#,##0.0"/> bookings of typical historical error.</dd></div>
    <div><dt>Weekly hours</dt><dd>Ridge regression forecasts the combined duration of appointments in the staffing window. Check the team calendar for specific slots.</dd></div>
    <div><dt>Planned staff hours</dt><dd><Value data={staffing} column=expected_hours fmt="#,##0.0"/> forecast hours + <Value data={staffing} column=buffer_hours fmt="#,##0.0"/> hours of historical error = <Value data={staffing} column=suggested_staff_hours fmt="#,##0.0"/> hours. Headline cards round to whole hours.</dd></div>
    <div><dt>Hours held open</dt><dd><Value data={staffing} column=expected_hours fmt="#,##0.0"/> forecast hours − <Value data={staffing} column=already_booked_hours fmt="#,##0.0"/> booked hours = <Value data={staffing} column=hours_to_keep_open fmt="#,##0.0"/> hours, with a minimum of zero.</dd></div>
  </dl>
</details>

<div class="card filters">
<Dropdown name=bk_team data={teams} value=team title="Team" multiple=true selectAllByDefault=true/>
<ButtonGroup name=bk_weeks title="Weeks shown">
  <ButtonGroupItem valueLabel="4 weeks" value=4/>
  <ButtonGroupItem valueLabel="12 weeks" value=12 default/>
  <ButtonGroupItem valueLabel="26 weeks" value=26/>
</ButtonGroup>
</div>

<p class="note">Filters apply to the team charts only.</p>

<div class="row2">
  <div class="card">
    <h3>Bookings per team</h3>

    <BarChart data={team_view} x=week y=bookings series=team type=stacked xFmt="d mmm" chartAreaHeight=220/>
  </div>
  <div class="card">
    <h3>Team share</h3>

    <BarChart data={team_total} x=team y=bookings swapXY=true colorPalette={['#2E9CB8']} chartAreaHeight=220 labels=true yAxisLabels=false yGridlines=false yMax={Math.max(...team_total.map(d => d.bookings ?? 0)) * 1.25}/>
  </div>
</div>

<div class="card">
  <h3>Forecast details</h3>
  <DataTable data={forecast} rowShading=false>
    <Column id=title title="Forecast"/>
    <Column id=period_start title="From" fmt="d mmm"/>
    <Column id=period_end title="To" fmt="d mmm"/>
    <Column id=prediction title="Expected" fmt="#,##0.0"/>
    <Column id=likely_low title="Low" fmt="#,##0"/>
    <Column id=likely_high title="High" fmt="#,##0"/>
    <Column id=already_booked title="Booked at forecast" fmt="#,##0"/>
  </DataTable>
</div>
