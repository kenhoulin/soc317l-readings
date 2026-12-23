# MetroBike days (random sample): codebook

Files: [`bike-day-sample.xlsx`](../bike-day-sample.xlsx), [`bike-day-sample.csv`](../bike-day-sample.csv). 40 rows, 6 columns. Frozen 2026-12-21.

**One row is:** one day.

**Who or what:** A random sample of 20 weekdays and 20 weekend days from the 264 days with trips between September 1, 2025 and May 24, 2026.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Date` | Interval (date) | The day. |
| `Weekday` | Nominal | Day of the week. |
| `DayType` | Nominal | Weekday (Monday to Friday) or Weekend. |
| `Weekend` | Nominal (0/1) | DayType as a number: 1 for a weekend day, 0 for a weekday. |
| `Trips` | Ratio | Number of trips that began that day. |
| `MeanMinutes` | Ratio | Mean length of that day's trips, in minutes. |

**What we changed:**

- The City's file already leaves out trips under 2 minutes and trips by staff.
- Left out 589 trips longer than 120 minutes (0.2 percent), many of which look like bikes that were not docked properly.
- September 1, 2025 to the morning of May 24, 2026, when the service paused for the summer.
- Drawn at random once with a fixed seed (317).
- Sorted by DayType: the 20 weekdays come first, then the 20 weekend days.

**Source:** Austin Transportation and Public Works. (n.d.). Austin MetroBike Trips [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/tyfh-5r8s>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
