# Adopted dogs and cats (random sample): codebook

Files: [`pets-sample.xlsx`](../pets-sample.xlsx), [`pets-sample.csv`](../pets-sample.csv). 1,000 rows, 9 columns. Frozen 2026-12-21.

**One row is:** one adoption.

**Who or what:** A random sample of 500 dog adoptions and 500 cat adoptions from the Austin Animal Center, May 2025 to December 21, 2026.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Species` | Nominal | Dog or Cat. |
| `Name` | Nominal | The animal's name in the shelter's records. Blank if none or unknown. (175 blank.) |
| `Sex` | Nominal | Male or Female. Blank if unknown. (2 blank.) |
| `Breed` | Nominal | Primary breed, as judged by shelter staff. |
| `Color` | Nominal | Primary coat color. |
| `BlackCoat` | Nominal (yes/no) | Yes if Color is exactly Black. Mixed names such as Black Brindle count as No. |
| `AgeYears` | Ratio | Age in years on arrival, from the recorded birth date, which is often an estimate. Blank if no usable birth date. (9 blank.) |
| `AdoptedMonth` | Interval (date) | Year and month of the adoption. |
| `DaysInShelter` | Ratio | Days from arrival to adoption, including time in foster care if the shelter counts it. |

**What we changed:**

- Kept adoptions only (any outcome whose name starts with Adopted). Transfers, returns to owners, and deaths are not in the file.
- Puppies count as dogs and kittens as cats.
- One row is one adoption. An animal that was returned and adopted again appears more than once.
- Drawn at random once with a fixed seed (317).

**Source:** Austin Animal Services. (n.d.). Austin Animal Center Outcomes [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/gsvs-ypi7>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
