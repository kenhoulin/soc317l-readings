# Restaurant inspections in pairs, ZIP code 78745 (small sample): codebook

Files: [`inspection-pairs-small.xlsx`](../inspection-pairs-small.xlsx), [`inspection-pairs-small.csv`](../inspection-pairs-small.csv). 150 rows, 6 columns. Frozen 2026-12-21.

**One row is:** one place that serves food, with its two most recent routine inspections.

**Who or what:** A random sample of 150 of the 245 places in ZIP code 78745 (South Austin) that have at least two routine inspections on record.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Restaurant` | Nominal | Name of the place. Chains appear once per location. |
| `ZIP` | Nominal | Five-digit ZIP code. Digits, but only a label. Blank if missing. |
| `PreviousDate` | Interval (date) | Date of the inspection before the latest one. |
| `PreviousScore` | Ratio | Score at that inspection, out of 100. |
| `LatestDate` | Interval (date) | Date of the latest inspection. |
| `LatestScore` | Ratio | Score at the latest inspection, out of 100. |

**What we changed:**

- Drawn at random once with a fixed seed (317) from the file Restaurant inspections in pairs, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Public Health. (n.d.). Food Establishment Inspection Scores [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/ecmv-9xxi>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
