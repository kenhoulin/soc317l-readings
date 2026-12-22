# Sources for chapters/10-statistical-significance.qmd and exercises/10-statistical-significance.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Fisher on 1 in 20 as a convenient limit. | https://psychclassics.yorku.ca/Fisher/Methods/chap3.htm | PRIMARY |
| American Statistical Association statement on p-values (2016). | https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf | PRIMARY |
| The dead salmon: 16 of 8,064 voxels active before correction. | http://prefrontal.org/files/posters/Bennett-Salmon-2009.pdf | PRIMARY (poster). The number of photographs differs between the poster and the paper. |
| The salmon was about 18 inches long, weighed 3.8 pounds, was not alive, and was asked what emotion the person in each photograph was feeling; voxel threshold p < 0.001. | same poster and the paper below | PRIMARY |
| Presented in 2009. | file name of the poster | Not confirmed in the text of the poster or paper. |
| The published paper. | https://w.mriquestions.com/uploads/3/4/5/7/34572113/bennett_salmon_journal_serendipity.pdf | PRIMARY |
| Ig Nobel Prize, 2012. | https://sites.utexas.edu/curtispe/2012/09/21/2012-ig-nobel-prizes-awarded/ | SECONDARY |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The practice set's callback study is a scenario modeled on audit studies in general. No result of a real audit study is quoted.

## Dataset numbers

- Everything under `ch10.*` in `_variables.yml` that comes from students is a summary computed by `tools/chapters/ch10.py` from the Sleep Study. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/10-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Dataset used (see `external-data/README.md`)

- Sleep Study: Onyper, Thacher, Gilbert, & Gradess (2012), *Chronobiology International* 29(3), 318-335. Data via Lock5 (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students. The codebook (https://rdrr.io/cran/Lock5Data/man/SleepStudy.html) states no sampling method, so the site says "not a random draw from any known population". PRIMARY.
