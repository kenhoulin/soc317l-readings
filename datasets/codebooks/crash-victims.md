# Serious crash victims: codebook

Files: [`crash-victims.xlsx`](../crash-victims.xlsx), [`crash-victims.csv`](../crash-victims.csv). 5,751 rows, 5 columns. Frozen 2026-12-21.

**One row is:** one person killed or seriously injured in a traffic crash.

**Who or what:** 5,751 people killed or seriously injured in crashes in Austin, 2016 to 2025. People with minor injuries or none are not in the file.

| Variable | Level | Meaning |
|:---|:---|:---|
| `Year` | Interval | Year of the crash. |
| `Mode` | Nominal | How the person was traveling: Car, SUV or truck, Motorcycle, Pedestrian, Bicycle, E-scooter, or Other. |
| `Outcome` | Ordinal | Seriously injured or Killed. |
| `Age` | Ratio | Age in years. Blank if missing or over 105. (97 blank.) |
| `Sex` | Nominal | As recorded by police. Blank if unknown. (6 blank.) |

**What we changed:**

- Exact dates, places, and ethnicity are left out to protect privacy.
- SUV or truck is the City's category Large passenger vehicle.
- The City may still revise recent years.

**Source:** Austin Transportation and Public Works, Vision Zero. (n.d.). Austin Crash Report Data: Crash Victim Demographic Records [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/xecs-rpy9>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
