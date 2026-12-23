# Sources for chapters/18-regression-2.qmd and exercises/18-regression-2.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Berkeley, fall 1973: 8,442 men applied and about 44 percent were admitted; 4,321 women and about 35 percent. The university asked Bickel. Women applied more to departments that admitted few. | https://www.refsmmat.com/posts/2016-05-08-simpsons-paradox-berkeley.html | SECONDARY |
| About as many departments favored women as favored men. | https://www.science.org/doi/10.1126/science.187.4175.398 | PRIMARY (abstract only, read in excerpts) |
| 108 urban areas; in 94 percent, formerly redlined areas are hotter; D areas are on average 2.6 degrees Celsius hotter than A areas; trees and pavement. | https://www.mdpi.com/2225-1154/8/1/12 | PRIMARY |
| Race was an explicit part of the HOLC grades, and Black areas were overwhelmingly graded D. | https://ncrc.org/mapping-inequality-there-were-no-dog-whistles-the-racism-was-loud-and-clear/ and https://dsl.richmond.edu/panorama/redlining/howandwhy | SECONDARY |
| The segregation was there before the maps (Fishback and others). | https://www.cambridge.org/core/product/A1BC46058B2EDCBD796977FF66B33FA3/core-reader | SECONDARY (read in an excerpt) |
| A HOLC map of Austin from 1935 exists. | https://maps.lib.utexas.edu/maps/historical/historic_tex_cities.html and https://dsl.richmond.edu/panorama/redlining/map/TX/Austin | PRIMARY (read in excerpts; one article dates the map 1934) |
| In the ToolPak, the X columns must be next to each other. | https://real-statistics.com/multiple-regression/multiple-regression-analysis/real-statistics-capabilities-for-multiple-regression/ and https://cameron.econ.ucdavis.edu/excel/ex61multipleregression.html | SECONDARY (no Microsoft page found) |
| LINEST: arguments, five rows of statistics, coefficients in reverse order. | https://support.microsoft.com/en-us/office/linest-function-84d7d0d9-6e50-4101-977a-fa7abf772b6d and https://support.google.com/docs/answer/3094249 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The paper on redlining does not say in its text whether Austin is one of the 108 areas. The chapter does not claim that it is.
- The colors and letters of the HOLC maps (green A to red D) are general knowledge; the maps can be seen at Mapping Inequality.
- 4.7 degrees Fahrenheit is our conversion of 2.6 degrees Celsius. The chapter says "about 5."
- That heat waves kill people, and that ground gets hotter than air, are general knowledge.
- The wording of the ToolPak's messages is paraphrased. That it does not accept blanks is from user reports.

## Dataset numbers

- Everything under `ch18.*` in `_variables.yml` is a summary computed by `tools/chapters/ch18.py` from `datasets/neighborhood-health.csv` and `datasets/bike-day-sample.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/18-*.svg` are drawn by the same script. Original work for this course.

## Datasets used

- City of Austin, Levers of Economic Mobility Index, 2026 release (Austin Equity and Inclusion), https://data.austintexas.gov/d/q7j6-qjnj: the tracts with no missing values, frozen in `datasets/neighborhood-health.xlsx`. PRIMARY.
- City of Austin, Austin MetroBike Trips (Austin Transportation and Public Works), https://data.austintexas.gov/d/tyfh-5r8s: see `data/sources-13-t-test.md`. PRIMARY.
