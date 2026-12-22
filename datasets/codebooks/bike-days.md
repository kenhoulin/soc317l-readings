# MetroBike trips by day: codebook

Files: [`bike-days.xlsx`](../bike-days.xlsx), [`bike-days.csv`](../bike-days.csv). 264 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one day.

**Who or what:** 264 days, September 1, 2025 to May 23, 2026, built by adding up 298,781 trips.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Date` | Interval (date) | The day. |
| `Weekday` | Nominal | Day of the week. |
| `DayType` | Nominal | Weekday (Monday to Friday) or Weekend. |
| `Trips` | Ratio | Number of trips that began that day. |
| `MeanMinutes` | Ratio | Mean length of that day's trips, in minutes. |

**What we changed:**

- The City's file already leaves out trips under 2 minutes and trips by staff.
- Left out 589 trips longer than 120 minutes (0.2 percent), many of which look like bikes that were not docked properly.
- September 1, 2025 to May 23, 2026, the last day before the service paused for the summer.

**Source:** Austin Transportation and Public Works. (n.d.). Austin MetroBike Trips [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/tyfh-5r8s>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
