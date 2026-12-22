# Sources for chapters/07-hypothesis.qmd and exercises/07-hypothesis.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Fisher's tea experiment: eight cups, four of each kind, 70 ways to choose, so 1 in 70 by chance; the quotation about the null hypothesis never being proved. | https://web.ma.utexas.edu/users/mcudina/m358k-lady-tasting-tea-original.pdf | PRIMARY (1956 reprint of the 1935 chapter). Fisher says only "a lady" and does not report how she did. |
| The lady was Muriel Bristol; William Roach; the reported result that she got every cup right. | https://en.wikipedia.org/wiki/Muriel_Bristol and https://en.wikipedia.org/wiki/Lady_tasting_tea | SECONDARY. The result is hearsay reported later, so the chapter says it was reported. |
| Which order she preferred: milk first (Wikipedia) or milk second (Science History Institute). | both pages | SECONDARY. The chapter says accounts differ. |
| Date and setting of the tea. | https://www.sciencehistory.org/stories/magazine/ronald-fisher-a-bad-cup-of-tea-and-the-birth-of-modern-statistics/ | SECONDARY |
| Meaning of EarlyClass, NumEarlyClass ("before 9 am"), ClassesMissed, and the two-week sleep diary. | https://rdrr.io/cran/Lock5Data/man/SleepStudy.html | PRIMARY (codebook) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.

## Dataset numbers

- Everything under `ch07.*` in `_variables.yml` that comes from students is a summary computed by `tools/chapters/ch07.py` from the Sleep Study. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/07-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Dataset used (see `external-data/README.md`)

- Sleep Study: Onyper, Thacher, Gilbert, & Gradess (2012), *Chronobiology International* 29(3), 318-335. Data via Lock5 (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students. The codebook (https://rdrr.io/cran/Lock5Data/man/SleepStudy.html) states no sampling method, so the site says "not a random draw from any known population". PRIMARY.
