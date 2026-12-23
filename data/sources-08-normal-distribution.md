# Sources for chapters/08-normal-distribution.qmd and exercises/08-normal-distribution.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Quetelet and the chest measurements of 5,738 Scottish soldiers. | https://www.galton.org/books/hereditary-genius/text/v1/galton-1869-genius60.html | SECONDARY (Galton 1869). Quetelet's table is known to contain transcription errors. |
| French conscripts: too many men just under the minimum height, taken as evidence of draft dodging. | https://bookdown.org/aquintela/EBE/el-papel-de-quetelet-en-la-relevancia-de-la-distribucion-normal.html and https://www.usu.edu/math/schneit/StatsHistory/EarlyDataAnalysts/Quetelet | SECONDARY. The two disagree on the figures (2,275 men against about 2,200 per 100,000; a cutoff of 1.57 m against 62 inches). |
| Quetelet's "average man". | https://mnstats.morris.umn.edu/introstat/history/w98/Quetelet.html | SECONDARY |
| Excel NORM.DIST, NORM.S.DIST, NORM.INV, STANDARDIZE: inputs and what they return. | https://support.microsoft.com/en-us/office/norm-dist-function-edb1cc14-a21c-4e53-839d-8082074c9f8d (others are linked in the chapter) | PRIMARY (vendor documentation) |
| Google Sheets has the same functions. | https://support.google.com/docs/table/25273?hl=en | PRIMARY for the list. The two-input form `NORM.S.DIST(z,TRUE)` was run in Google Sheets and matched Excel in an outside compatibility test (https://canispreadsheet.com/functions/norm.s.dist.html, tested August 31, 2026). SECONDARY; not run by us. |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.

## Dataset numbers

- Everything under `ch08.*` in `_variables.yml` that comes from a dataset is a summary computed by `tools/chapters/ch08.py` from `datasets/neighborhoods.csv`. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/08-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Dataset used (see `datasets/codebooks/neighborhoods.md`)

- Austin Equity and Inclusion. Levers of Economic Mobility Index (LEMI), 2026 release. City of Austin, Texas Open Data Portal, https://data.austintexas.gov/d/q7j6-qjnj. Retrieved December 21, 2026. 249 census tracts. PRIMARY.
