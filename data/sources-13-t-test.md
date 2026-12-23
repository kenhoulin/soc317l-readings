# Sources for chapters/13-t-test.qmd and exercises/13-t-test.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Lanarkshire, spring 1930: about 10,000 children got three-quarters of a pint of milk a day for four months, and about 10,000 were controls. Chosen by ballot or alphabet, then teachers substituted children. Controls started out taller and heavier. Student's likely reason, and his proposal of 50 pairs of identical twins with a coin toss. | https://www.gwern.net/doc/statistics/decision/1931-student.pdf | PRIMARY |
| The same experiment: the actual counts were lower (18,214 in one table). The chapter says "about 10,000" for each group. | https://pmc.ncbi.nlm.nih.gov/articles/PMC9867657/ | SECONDARY |
| Douglas Bowman left Google in 2009: "so they're testing 41 shades between each blue." The 3, 4, or 5 pixel line is in the same post. | https://stopdesign.com/archive/2009/03/20/goodbye-google.html | PRIMARY |
| The New York Times passage on the 41 blues, as quoted by Kottke. | https://kottke.org/09/03/google-and-design | SECONDARY |
| T.TEST(array1, array2, tails, type) returns a probability, not t. Types 1, 2, and 3. It does not check the predicted direction. | https://support.microsoft.com/en-us/office/t-test-function-d4e08ec3-c545-485f-962e-276f7cbed055 | PRIMARY (vendor documentation) |
| T.DIST.2T needs a positive t. T.INV.2T gives the two-tailed critical value. | https://support.microsoft.com/en-us/office/t-dist-2t-function-198e9340-e360-4230-bd21-f52f22ff5c28 and https://support.microsoft.com/en-us/office/t-inv-2t-function-ce72ea19-ec6c-4be7-bed2-b9baf2264f17 | PRIMARY (vendor documentation) |
| Google Sheets has T.TEST with the same arguments. | https://support.google.com/docs/answer/6055837 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The description of A/B testing in the fun fact is general knowledge. The chapter does not say what Google's test found, because no reliable report was found.
- Moving bikes between stations (section 1) is a scene. The coworker's theory is not a sourced claim.

## Dataset numbers

- Everything under `ch13.*` in `_variables.yml` is a summary computed by `tools/chapters/ch13.py` from `datasets/bike-day-sample.csv` and `datasets/inspection-pairs.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/13-*.svg` are drawn by the same script. Original work for this course.

## Datasets used

- City of Austin, Austin MetroBike Trips (Austin Transportation and Public Works), https://data.austintexas.gov/d/tyfh-5r8s: totals and mean minutes for 20 weekdays and 20 weekend days drawn at random, frozen in `datasets/bike-day-sample.xlsx`. PRIMARY.
- City of Austin, Food Establishment Inspection Scores (Austin Public Health), https://data.austintexas.gov/d/ecmv-9xxi: the last two routine inspections of each place, frozen in `datasets/inspection-pairs.xlsx`. All such places, not a random sample. PRIMARY.
