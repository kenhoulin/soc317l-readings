# MetroBike trips (random sample): codebook

Files: [`bike-trips.xlsx`](../bike-trips.xlsx), [`bike-trips.csv`](../bike-trips.csv). 500 rows, 7 columns. Frozen 2026-12-21.

**One row is:** one bike-share trip.

**Who or what:** A random sample of 500 trips from the 298,781 MetroBike trips taken between September 1, 2025 and May 23, 2026.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Date` | Interval (date) | Day the trip began. |
| `Weekday` | Nominal | Day of the week. |
| `DayType` | Nominal | Weekday (Monday to Friday) or Weekend. |
| `Hour` | Interval | Hour the trip began, 0 to 23. |
| `Pass` | Nominal | Annual, 31 Day Pass, 1 Day Pass, or Pay as you ride. |
| `StartStation` | Nominal | Station where the bike was checked out. |
| `Minutes` | Ratio | Length of the trip in minutes, rounded to one decimal. |

**What we changed:**

- The City's file already leaves out trips under 2 minutes and trips by staff.
- Left out 589 trips longer than 120 minutes (0.2 percent), many of which look like bikes that were not docked properly.
- September 1, 2025 to May 23, 2026, the last day before the service paused for the summer.
- Drawn at random once with a fixed seed (317).

**Source:** Austin Transportation and Public Works. (n.d.). Austin MetroBike Trips [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/tyfh-5r8s>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
