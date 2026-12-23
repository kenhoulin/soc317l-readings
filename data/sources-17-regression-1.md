# Sources for chapters/17-regression-1.qmd and exercises/17-regression-1.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Piazzi discovered Ceres on January 1, 1801, and followed it for 41 days. Gauss computed an orbit. It was found again in December 1801. | https://mathshistory.st-andrews.ac.uk/HistTopics/Missing_Planet/ and https://mathshistory.st-andrews.ac.uk/Extras/Gauss_preface/ | SECONDARY; PRIMARY (Gauss's preface, translated) |
| Legendre published least squares in 1805. Gauss published in 1809 and claimed to have used it since 1795. The dispute. | https://projecteuclid.org/journals/annals-of-statistics/volume-9/issue-3/Gauss-and-the-Invention-of-Least-Squares/10.1214/aos/1176345451.full | SECONDARY |
| Kahneman and the flight instructors. | https://www.nobelprize.org/prizes/economic-sciences/2002/kahneman/biographical/ | PRIMARY (blocked to automated reading; checked in a copy at https://news.ycombinator.com/item?id=9896931 and in https://stats.libretexts.org/Bookshelves/Introductory_Statistics/Introductory_Statistics_(Lane)/14:_Regression/14.07:_Regression_Toward_the_Mean) |
| Galton (1886): children of very tall parents were on average closer to the mean. The word "regression." | https://www.york.ac.uk/depts/maths/histstat/galton_reg.htm | PRIMARY (transcription) |
| Vision Zero in Austin: the goal is no traffic deaths or serious injuries. | https://www.austintexas.gov/visionzero | PRIMARY |
| The 2016 plan set 2025 as the date, and a 2019 audit found that unlikely. | https://www.kut.org/transportation/2019-09-26/austin-eliminating-traffic-deaths-by-2025-a-remote-possibility-city-audit-finds | SECONDARY |
| Austin's population in the 2010 census: 790,390. | https://www.census.gov/quickfacts/fact/table/austincitytexas/PST045225 | PRIMARY (read in a search excerpt) |
| Austin's population on July 1, 2025: 1,002,632 (estimate). | https://www.census.gov/newsroom/press-releases/2026/vintage-2025-city-town-pop-estimates.html | PRIMARY |
| From October 1, 2021, Austin police no longer go to crashes in which nobody is hurt, no vehicle needs a tow, and no driver seems impaired. | https://communityimpact.com/central-austin/austin-police-department-to-no-longer-respond-to-scene-of-some-nonemergency-calls/ | SECONDARY |
| SLOPE, INTERCEPT, RSQ, and FORECAST.LINEAR take the known Y values before the known X values. | https://support.microsoft.com/en-us/office/slope-function-11fb8f97-3117-4813-98aa-61d7e01276b9, https://support.microsoft.com/en-us/office/intercept-function-2a9b74e2-9d47-4772-b663-3bca70bf63ef, https://support.microsoft.com/en-us/office/rsq-function-d7161715-250d-4a01-b80d-a8364f2be08f, https://support.microsoft.com/en-us/office/forecast-and-forecast-linear-functions-50ca49c9-7b40-4892-94e4-7ad38bbeda99 | PRIMARY (vendor documentation) |
| The same functions in Google Sheets. | https://support.google.com/docs/answer/3094048, https://support.google.com/docs/answer/3093632, https://support.google.com/docs/answer/3094099, https://support.google.com/docs/answer/3094000 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- Whether Gauss used least squares for the orbit of Ceres is disputed. The chapter says so.
- Gauss was 24 in 1801 (born in 1777), and the recovery of Ceres made him famous. General knowledge.
- The chapter gives no reason for the rise in deaths. It reports the population and the number of crashes, and leaves the cause open.
- How much the 2021 change in police response lowered the number of crashes on record was not measured. The chapter says that fewer "may be recorded."
- Deaths per 1,000 recorded crashes divide `Deaths` by `Crashes` in the file, for 2010 and 2025. Growth "going by the line" compares the line's values for 2010 and 2025.
- Years are not a random sample, and one year is not independent of the next. The data callout says so.

## Dataset numbers

- Everything under `ch17.*` in `_variables.yml` is a summary computed by `tools/chapters/ch17.py` from `datasets/crashes-by-year.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/17-*.svg` are drawn by the same script. Original work for this course.
- Deaths per 100,000 residents in 2010 and 2025 divide the counts in the file by the two population figures above. The figures are entered in `tools/chapters/ch17.py`.

## Datasets used

- City of Austin crash records (Austin Transportation and Public Works), counted by year and frozen in `datasets/crashes-by-year.xlsx`. The link is in `datasets/codebooks/crashes-by-year.md`. PRIMARY.
