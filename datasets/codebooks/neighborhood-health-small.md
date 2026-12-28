# Austin neighborhoods: heat, income, and life expectancy (small sample): codebook

Files: [`neighborhood-health-small.xlsx`](../neighborhood-health-small.xlsx), [`neighborhood-health-small.csv`](../neighborhood-health-small.csv). 150 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one census tract, a neighborhood of roughly 4,000 people.

**Who or what:** A random sample of 150 of the 214 census tracts in Austin with no missing values in these columns.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Tract` | Nominal | Census tract number. A label, not a quantity. |
| `LifeExpectancy` | Ratio | Life expectancy at birth, in years. |
| `SurfaceTempF` | Interval | Highest land surface temperature in summer 2024, in degrees Fahrenheit, from satellite images. The ground gets hotter than the air. |
| `Income10K` | Ratio | Median household income in units of $10,000, so 7.5 means $75,000. 25 means more than $250,000. |
| `NoDiplomaPct` | Ratio | Percent of adults 25 and older without a high school diploma. |

**What we changed:**

- Drawn at random once with a fixed seed (317) from the file Austin neighborhoods: heat, income, and life expectancy, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Equity and Inclusion. (n.d.). Levers of Economic Mobility Index (LEMI), 2026 release [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/q7j6-qjnj>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
