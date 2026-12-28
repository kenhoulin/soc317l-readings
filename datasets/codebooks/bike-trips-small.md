# MetroBike trips (small sample): codebook

Files: [`bike-trips-small.xlsx`](../bike-trips-small.xlsx), [`bike-trips-small.csv`](../bike-trips-small.csv). 150 rows, 7 columns. Frozen 2026-12-21.

**One row is:** one bike-share trip.

**Who or what:** A random sample of 150 trips from the 298,781 MetroBike trips taken between September 1, 2025 and May 24, 2026.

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

- Drawn at random once with a fixed seed (317) from the file MetroBike trips (random sample), and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Transportation and Public Works. (n.d.). Austin MetroBike Trips [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/tyfh-5r8s>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
