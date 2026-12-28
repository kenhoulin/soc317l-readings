# Adopted dogs and cats (small sample): codebook

Files: [`pets-small.xlsx`](../pets-small.xlsx), [`pets-small.csv`](../pets-small.csv). 150 rows, 9 columns. Frozen 2026-12-21.

**One row is:** one adoption.

**Who or what:** A random sample of 75 cat adoptions and 75 dog adoptions from the Austin Animal Center, May 2025 to December 21, 2026.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Species` | Nominal | Dog or Cat. |
| `Name` | Nominal | The animal's name in the shelter's records. Blank if none or unknown. (26 blank.) |
| `Sex` | Nominal | Male or Female. Blank if unknown. |
| `Breed` | Nominal | Primary breed, as judged by shelter staff. |
| `Color` | Nominal | Primary coat color. |
| `BlackCoat` | Nominal (yes/no) | Yes if Color is exactly Black. Mixed names such as Black Brindle count as No. |
| `AgeYears` | Ratio | Age in years on arrival, from the recorded birth date, which is often an estimate. Blank if no usable birth date. (1 blank.) |
| `AdoptedMonth` | Interval (date) | Year and month of the adoption. |
| `DaysInShelter` | Ratio | Days from arrival to adoption, including time in foster care if the shelter counts it. |

**What we changed:**

- Sorted by species: the 75 cats come first, then the 75 dogs.
- Drawn at random once with a fixed seed (317) from the file Adopted dogs and cats (random sample), and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same.

**Source:** Austin Animal Services. (n.d.). Austin Animal Center Outcomes [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/gsvs-ypi7>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
