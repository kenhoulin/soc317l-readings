# Austin neighborhoods (small sample): codebook

Files: [`neighborhoods-small.xlsx`](../neighborhoods-small.xlsx), [`neighborhoods-small.csv`](../neighborhoods-small.csv). 150 rows, 12 columns. Frozen 2026-12-21.

**One row is:** one census tract, a neighborhood of roughly 4,000 people.

**Who or what:** A random sample of 150 of the 249 census tracts that lie wholly or partly in Austin.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Tract` | Nominal | Census tract number. A label, not a quantity. |
| `County` | Nominal | Travis, Williamson, or Hays. |
| `Population` | Ratio | Number of residents. |
| `MedianIncome` | Ratio | Median household income in dollars. 250001 means more than $250,000. Blank if not available. (2 blank.) |
| `PovertyPct` | Ratio | Percent of residents below the poverty line. Students living off campus are counted. |
| `UninsuredPct` | Ratio | Percent of residents without health insurance. |
| `NoDiplomaPct` | Ratio | Percent of adults 25 and older without a high school diploma. |
| `Age18to24Pct` | Ratio | Percent of residents aged 18 to 24. |
| `FemalePct` | Ratio | Percent of residents who are female. |
| `SurfaceTempF` | Interval | Highest land surface temperature in summer 2024, in degrees Fahrenheit, from satellite images. The ground gets hotter than the air. |
| `EvictionRate` | Ratio | Eviction cases filed in 2024 per 100 renter-occupied homes. Blank where the City has no value, mostly outside Travis County. (18 blank.) |
| `LifeExpectancy` | Ratio | Life expectancy at birth, in years. Blank if not available. (20 blank.) |

**What we changed:**

- Drawn at random once with a fixed seed (317) from the file Austin neighborhoods, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Equity and Inclusion. (n.d.). Levers of Economic Mobility Index (LEMI), 2026 release [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/q7j6-qjnj>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
