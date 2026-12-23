# Days in the shelter, four breeds (random samples): codebook

Files: [`dog-breeds.xlsx`](../dog-breeds.xlsx), [`dog-breeds.csv`](../dog-breeds.csv). 50 rows, 4 columns. Frozen 2026-12-21.

**One row is:** four separate dogs, one per column. Dogs in the same row have nothing to do with each other.

**Who or what:** Random samples of 50 adoptions each from the four most common breed labels, Austin Animal Center, May 2025 to December 21, 2026.

| Variable | Level | Meaning |
|:---|:---|:---|
| `PitBull` | Ratio | Days from arrival to adoption, dogs labeled American Pit Bull Terrier. |
| `Chihuahua` | Ratio | The same, dogs labeled Chihuahua - Smooth. |
| `GermanShepherd` | Ratio | The same, dogs labeled German Shepherd. |
| `Labrador` | Ratio | The same, dogs labeled Labrador Retriever. |

**What we changed:**

- Drawn from the file Adopted dogs, where each dog is one row. Here each breed is one column, the layout that Excel's Anova tool needs.
- Breeds are the shelter staff's best guess, usually by eye.
- Drawn at random once with a fixed seed (317).

**Source:** Austin Animal Services. (n.d.). Austin Animal Center Outcomes [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from <https://data.austintexas.gov/d/gsvs-ypi7>

**Terms:** [City of Austin Open Data terms of use](https://data.austintexas.gov/stories/s/ranj-cccq).
