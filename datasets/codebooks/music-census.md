# Austin Music Census: codebook

Files: [`music-census.xlsx`](../music-census.xlsx), [`music-census.csv`](../music-census.csv). 2,059 rows, 9 columns. Frozen 2026-12-21.

**One row is:** one person who works in Austin music.

**Who or what:** 2,059 people who work in Austin music and chose to answer an online survey in 2022. It is called a census, but people volunteered, so it is not a count of everyone and not a random sample.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Role` | Nominal | Creative (such as musicians), Industry, or Venue. |
| `YearsExperience` | Ordinal | Years in music: Less than 3, 3 to 5, 6 to 10, More than 10. (81 blank.) |
| `Housing` | Nominal | Homeowner, Renter, or Other (such as sharing without a lease, or no stable housing). (440 blank.) |
| `RentStruggle` | Nominal (yes/no) | Yes if the person listed rent or mortgage among the things they struggle to afford. (429 blank.) |
| `HealthInsurance` | Nominal (yes/no) | Has health insurance now. Don't know is blank. (416 blank.) |
| `StayInAustin` | Ordinal | Plans to stay in Austin: Definitely No, Maybe No, Unsure, Maybe Yes, Definitely Yes. (160 blank.) |
| `LivesInAustin` | Nominal (yes/no) | Lives in the City of Austin. |
| `DistanceMiles` | Ratio | Distance of home in miles. The City's file does not say from where; the column is called residence distance from. |
| `AgeGroup` | Ordinal | 18 to 24, 25 to 39, 40 to 54, 55 to 64, 65 or more. (485 blank.) |

**What we changed:**

- Kept 9 of the 107 columns, and only people who said which part of the music world they work in.
- Race, gender, and sexual orientation are left out to protect privacy.
- Housing answers with several choices were grouped: any answer with Homeowner is Homeowner, otherwise any with Renter is Renter.
- Many people skipped questions. A skipped question is a blank cell.

**Source:** Austin Arts, Culture, Music, and Entertainment. (n.d.). 2022 Music Census Details [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/an3p-3yqx>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
