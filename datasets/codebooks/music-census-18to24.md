# Austin Music Census, ages 18 to 24: codebook

Files: [`music-census-18to24.xlsx`](../music-census-18to24.xlsx), [`music-census-18to24.csv`](../music-census-18to24.csv). 93 rows, 9 columns. Frozen 2026-12-21.

**One row is:** one person who works in Austin music.

**Who or what:** All 93 people in the Austin Music Census who gave their age as 18 to 24. This is every such person in the file, not a sample of them. Like everyone in the census, they volunteered, so they are not a random sample of young music workers.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Role` | Nominal | Creative (such as musicians), Industry, or Venue. |
| `YearsExperience` | Ordinal | Years in music: Less than 3, 3 to 5, 6 to 10, More than 10. |
| `Housing` | Nominal | Homeowner, Renter, or Other (such as sharing without a lease, or no stable housing). |
| `RentStruggle` | Nominal (yes/no) | Yes if the person listed rent or mortgage among the things they struggle to afford. |
| `HealthInsurance` | Nominal (yes/no) | Has health insurance now. Don't know is blank. (3 blank.) |
| `StayInAustin` | Ordinal | Plans to stay in Austin: Definitely No, Maybe No, Unsure, Maybe Yes, Definitely Yes. |
| `LivesInAustin` | Nominal (yes/no) | Lives in the City of Austin. |
| `DistanceMiles` | Ratio | Distance of the person's home from downtown Austin, in miles. |
| `AgeGroup` | Ordinal | 18 to 24, 25 to 39, 40 to 54, 55 to 64, 65 or more. |

**What we changed:**

- Kept only the rows where AgeGroup is 18 to 24.
- Taken from the file Austin Music Census, and kept in that file's row order. That file's codebook says how the data were cleaned.
- Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers describe a larger group than this file does.

**Source:** Austin Arts, Culture, Music, and Entertainment. (n.d.). 2022 Music Census Details [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/an3p-3yqx>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
