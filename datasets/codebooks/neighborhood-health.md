# Austin neighborhoods: heat, income, and life expectancy: codebook

Files: [`neighborhood-health.xlsx`](../neighborhood-health.xlsx), [`neighborhood-health.csv`](../neighborhood-health.csv). 214 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one census tract, a neighborhood of roughly 4,000 people.

**Who or what:** 214 census tracts in Austin with no missing values in these columns.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Tract` | Nominal | Census tract number. A label, not a quantity. |
| `LifeExpectancy` | Ratio | Life expectancy at birth, in years. |
| `SurfaceTempF` | Interval | Highest land surface temperature in summer 2024, in degrees Fahrenheit, from satellite images. The ground gets hotter than the air. |
| `Income10K` | Ratio | Median household income in units of $10,000, so 7.5 means $75,000. 25 means more than $250,000. |
| `NoDiplomaPct` | Ratio | Percent of adults 25 and older without a high school diploma. |

**What we changed:**

- Taken from the file Austin neighborhoods. Tracts with a blank in any of these columns are left out, because Excel's Regression tool does not accept blanks.
- Income is divided by 10,000 so that one unit is a meaningful step.
- Income and education are Census Bureau survey estimates (2024 American Community Survey, 5-year), so each has a margin of error.

**Source:** Austin Equity and Inclusion. (n.d.). Levers of Economic Mobility Index (LEMI), 2026 release [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/q7j6-qjnj>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
