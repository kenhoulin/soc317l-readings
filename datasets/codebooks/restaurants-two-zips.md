# Restaurant inspections, two ZIP codes (small sample): codebook

Files: [`restaurants-two-zips.xlsx`](../restaurants-two-zips.xlsx), [`restaurants-two-zips.csv`](../restaurants-two-zips.csv). 150 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one place that serves food, at its most recent routine inspection.

**Who or what:** A random sample of 75 of the 280 places in ZIP code 78702 (East Austin) and 75 of the 346 places in ZIP code 78704 (South Austin).

| Variable | Level | Meaning |
|:---|:---|:---|
| `Restaurant` | Nominal | Name of the place. Chains appear once per location. |
| `ZIP` | Nominal | Five-digit ZIP code. Digits, but only a label. Blank if missing. |
| `InspectionDate` | Interval (date) | Date of the inspection, December 2023 to November 2026. |
| `Score` | Ratio | Inspection score out of 100. Higher is better. |
| `Color` | Ordinal | The City's color band: Red (under 70), Yellow (70 to 89), Green (90 or more). |

**What we changed:**

- Sorted by ZIP code: the 75 places in 78702 come first, then the 75 places in 78704.
- Drawn at random once with a fixed seed (317) from the file Restaurant inspections, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Public Health. (n.d.). Food Establishment Inspection Scores [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/ecmv-9xxi>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
