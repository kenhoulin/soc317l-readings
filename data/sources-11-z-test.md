# Sources for chapters/11-z-test.qmd and exercises/11-z-test.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Arbuthnot (1710): 82 years of London christenings, 1629-1710, more males each year; one half to the 82nd power; Divine Providence; men's more dangerous lives. | https://www.york.ac.uk/depts/maths/histstat/arbuthnot.htm | PRIMARY (text of the paper) |
| Often called the first test of significance; Scottish physician and satirist. | https://en.wikipedia.org/wiki/John_Arbuthnot | SECONDARY |
| Body temperature: 148 healthy adults aged 18 to 40, mean 98.2 F, 98.6 "should be abandoned as a concept relevant to clinical thermometry". | https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:1302471%20AND%20SRC:MED&resultType=core&format=json | PRIMARY (abstract of Mackowiak et al. 1992) |
| 700 readings. | https://jse.amstat.org/v4n2/datasets.shoemaker.html | SECONDARY. Its standard deviation of 0.73 comes from a reconstructed set of 130 values, not from the study, so it is not quoted. |
| Overtime pay after 40 hours for covered workers. | https://www.dol.gov/agencies/whd/flsa | PRIMARY |
| Z.TEST returns the upper-tail area; uses the sample SD when sigma is omitted; two-tailed formula with MIN. | https://support.microsoft.com/en-us/office/z-test-function-d633d5a3-2031-4614-a016-92180ad82bee | PRIMARY (vendor documentation) |
| Inspection scores are out of 100; color bands Red (under 70), Yellow (70 to 89), Green (90 or more). | `datasets/codebooks/restaurants.md` (City data: https://data.austintexas.gov/d/ecmv-9xxi) | PRIMARY |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- Wunderlich as the origin of 98.6: general knowledge, stated only as "credited to". Details of his study were not verified.
- Teaching choice: a non-directional hypothesis gets a two-tailed p-value (or one tail compared with half of alpha). Some older course slides compare one tail with 5 percent. The two rules agree; one tail and two tails disagree about significance for ZIP code 78702 (one tail .043, two tails .085).

## Dataset numbers

- Everything under `ch11.*` in `_variables.yml` is a summary computed by `tools/chapters/ch11.py` from `datasets/restaurants.csv`, including the mean of all places in the file (`ch11.allmean`). Typed numbers in hand-worked examples, the widget prompts, and the practice set are checked by `assert` in the same file.
- The figures `images/11-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Dataset used

- City of Austin, Food Establishment Inspection Scores (Austin Public Health), https://data.austintexas.gov/d/ecmv-9xxi, frozen 2026-12-21 in `datasets/restaurants.xlsx`. All places at their latest routine inspection, not a random sample. PRIMARY.
