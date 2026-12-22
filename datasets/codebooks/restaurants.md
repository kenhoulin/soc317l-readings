# Restaurant inspections: codebook

Files: [`restaurants.xlsx`](../restaurants.xlsx), [`restaurants.csv`](../restaurants.csv). 6,417 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one place that serves food, at its most recent routine inspection.

**Who or what:** 6,417 places that serve food in the Austin area, mostly restaurants, but also school kitchens, clubs, and stores.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Restaurant` | Nominal | Name of the place. Chains appear once per location. |
| `ZIP` | Nominal | Five-digit ZIP code. Digits, but only a label. Blank if missing. (2 blank.) |
| `InspectionDate` | Interval (date) | Date of the inspection, December 2023 to November 2026. |
| `Score` | Ratio | Inspection score out of 100. Higher is better. |
| `Color` | Ordinal | The City's color band: Red (under 70), Yellow (70 to 89), Green (90 or more). |

**What we changed:**

- Kept each place's latest routine inspection. Follow-up inspections are left out.
- Left out blank scores and a few scores of 0, which look like missing entries.
- Sorted by ZIP code, so each ZIP code sits in one block of rows.

**Source:** Austin Public Health. (n.d.). Food Establishment Inspection Scores [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/ecmv-9xxi>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
