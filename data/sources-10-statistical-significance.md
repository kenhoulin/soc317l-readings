# Sources for chapters/10-statistical-significance.qmd and exercises/10-statistical-significance.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Fisher on 1 in 20 as a convenient limit. | https://psychclassics.yorku.ca/Fisher/Methods/chap3.htm | PRIMARY |
| American Statistical Association statement on p-values (2016). | https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf | PRIMARY |
| The dead salmon: 16 of 8,064 voxels active before correction. | http://prefrontal.org/files/posters/Bennett-Salmon-2009.pdf | PRIMARY (poster). The number of photographs differs between the poster and the paper. |
| The salmon was about 18 inches long, weighed 3.8 pounds, was not alive, and was asked what emotion the person in each photograph was feeling; voxel threshold p < 0.001. | same poster and the paper below | PRIMARY |
| Presented in 2009. | file name of the poster | Not confirmed in the text of the poster or paper. The chapter no longer states a year: it says "first shown on a research poster." |
| The published paper. | https://w.mriquestions.com/uploads/3/4/5/7/34572113/bennett_salmon_journal_serendipity.pdf | PRIMARY |
| Ig Nobel Prize, 2012 (neuroscience). Improbable Research's list of winners. Read through the Internet Archive copy of 2021-06-17 on 2026-12-23. | https://improbable.com/ig-about/winners/ | PRIMARY |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The practice set's callback study is a scenario modeled on audit studies in general. No result of a real audit study is quoted.

## Dataset numbers

- Everything under `ch10.*` in `_variables.yml` is a summary computed by `tools/chapters/ch10.py` from the Austin files in `datasets/`. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/10-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Datasets used (see `datasets/README.md` and `datasets/codebooks/`)

- Adopted dogs (`datasets/adopted-dogs.xlsx`) and the random sample of adopted dogs and cats (`datasets/pets-sample.xlsx`): Austin Animal Services, Austin Animal Center Outcomes, City of Austin Open Data Portal (https://data.austintexas.gov/d/gsvs-ypi7), retrieved December 21, 2026. PRIMARY.
- The interactive's standard deviation of 8 points is an assumption stated to the reader, not a computed or quoted figure.
