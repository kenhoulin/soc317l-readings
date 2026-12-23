# Sources for chapters/07-hypothesis.qmd and exercises/07-hypothesis.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Fisher's tea experiment: eight cups, four of each kind, 70 ways to choose, so 1 in 70 by chance; the quotation about the null hypothesis never being proved. | https://web.ma.utexas.edu/users/mcudina/m358k-lady-tasting-tea-original.pdf | PRIMARY (1956 reprint of the 1935 chapter). Fisher says only "a lady" and does not report how she did. |
| The lady was Muriel Bristol; William Roach; the reported result that she got every cup right. | https://en.wikipedia.org/wiki/Muriel_Bristol and https://en.wikipedia.org/wiki/Lady_tasting_tea | SECONDARY. The result is hearsay reported later, so the chapter says it was reported. |
| Which order she preferred: milk first (Wikipedia) or milk second (Science History Institute). | both pages | SECONDARY. The chapter says accounts differ. |
| Date and setting of the tea. | https://www.sciencehistory.org/stories/magazine/ronald-fisher-a-bad-cup-of-tea-and-the-birth-of-modern-statistics/ | SECONDARY |
| Excel AVERAGEIF(range, criteria, [average_range]). (Accessed 2026-12-23.) | https://support.microsoft.com/en-us/excel/functions/averageif-function | PRIMARY (vendor documentation) |
| AVERAGEIF and COUNTIF exist in Google Sheets. (Accessed 2026-12-23.) | https://support.google.com/docs/answer/3256529?hl=en and https://support.google.com/docs/answer/3093480?hl=en | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.

## Dataset numbers

- Everything under `ch07.*` in `_variables.yml` is a summary computed by `tools/chapters/ch07.py` from the Austin files in `datasets/`.
- The figures `images/07-directions.svg` and `07-black-dogs.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Datasets used (see `datasets/README.md` and `datasets/codebooks/`)

- Adopted dogs (`datasets/adopted-dogs.xlsx`) and the random sample of adopted dogs and cats (`datasets/pets-sample.xlsx`): Austin Animal Services, Austin Animal Center Outcomes, City of Austin Open Data Portal (https://data.austintexas.gov/d/gsvs-ypi7), retrieved December 21, 2026. PRIMARY.
- `images/07-adoption.svg` is a hand-drawn illustration. It shows no real dog, shelter page, or record.
