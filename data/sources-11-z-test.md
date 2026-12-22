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
| Seven or more hours of sleep for adults. | https://pmc.ncbi.nlm.nih.gov/articles/PMC4434546/ | PRIMARY |
| Z.TEST returns the upper-tail area; uses the sample SD when sigma is omitted; two-tailed formula with MIN. | https://support.microsoft.com/en-us/office/z-test-function-d633d5a3-2031-4614-a016-92180ad82bee | PRIMARY (vendor documentation) |
| Sleep hours come from a two-week sleep diary. | https://rdrr.io/cran/Lock5Data/man/SleepStudy.html | PRIMARY (codebook) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- Wunderlich as the origin of 98.6: general knowledge, stated only as "credited to". Details of his study were not verified.
- Teaching choice: a non-directional hypothesis gets a two-tailed p-value (or one tail compared with half of alpha). Some older course slides compare one tail with 5 percent. The two rules disagree for weeknight sleep (one tail .034, two tails .068).

## Dataset numbers

- Everything under `ch11.*` in `_variables.yml` that comes from students is a summary computed by `tools/chapters/ch11.py` from the Sleep Study. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/11-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Dataset used (see `external-data/README.md`)

- Sleep Study: Onyper, Thacher, Gilbert, & Gradess (2012), *Chronobiology International* 29(3), 318-335. Data via Lock5 (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students. The codebook (https://rdrr.io/cran/Lock5Data/man/SleepStudy.html) states no sampling method, so the site says "not a random draw from any known population". PRIMARY.
