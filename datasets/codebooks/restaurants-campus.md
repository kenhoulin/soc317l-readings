# Restaurant inspections near campus: codebook

Files: [`restaurants-campus.xlsx`](../restaurants-campus.xlsx), [`restaurants-campus.csv`](../restaurants-campus.csv). 194 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one place that serves food, at its most recent routine inspection.

**Who or what:** All 194 places that serve food in ZIP code 78705, which covers West Campus and the blocks north of campus: restaurants, coffee shops, and the kitchens of dorms and co-ops. This is every such place in the file, not a sample of them.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Restaurant` | Nominal | Name of the place. Chains appear once per location. |
| `ZIP` | Nominal | Five-digit ZIP code. Digits, but only a label. Blank if missing. |
| `InspectionDate` | Interval (date) | Date of the inspection, December 2023 to November 2026. |
| `Score` | Ratio | Inspection score out of 100. Higher is better. |
| `Color` | Ordinal | The City's color band: Red (under 70), Yellow (70 to 89), Green (90 or more). |

**What we changed:**

- Kept only ZIP code 78705.
- Taken from the file Restaurant inspections, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers describe a larger group than this file does.

**Source:** Austin Public Health. (n.d.). Food Establishment Inspection Scores [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/ecmv-9xxi>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
