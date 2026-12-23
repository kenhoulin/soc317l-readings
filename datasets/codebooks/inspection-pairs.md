# Restaurant inspections in pairs: codebook

Files: [`inspection-pairs.xlsx`](../inspection-pairs.xlsx), [`inspection-pairs.csv`](../inspection-pairs.csv). 5,248 rows, 6 columns. Frozen 2026-12-21.

**One row is:** one place that serves food, with its two most recent routine inspections.

**Who or what:** 5,248 places that serve food in the Austin area and have at least two routine inspections on record.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Restaurant` | Nominal | Name of the place. Chains appear once per location. |
| `ZIP` | Nominal | Five-digit ZIP code. Digits, but only a label. Blank if missing. (2 blank.) |
| `PreviousDate` | Interval (date) | Date of the inspection before the latest one. |
| `PreviousScore` | Ratio | Score at that inspection, out of 100. |
| `LatestDate` | Interval (date) | Date of the latest inspection. |
| `LatestScore` | Ratio | Score at the latest inspection, out of 100. |

**What we changed:**

- Kept each place's two latest routine inspections. Follow-up inspections are left out, and so are places with only one routine inspection.
- Left out blank scores and a few scores of 0, which look like missing entries.
- Sorted by ZIP code, so each ZIP code sits in one block of rows.

**Source:** Austin Public Health. (n.d.). Food Establishment Inspection Scores [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/ecmv-9xxi>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
