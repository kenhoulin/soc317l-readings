# Sources for chapters/12-confidence-intervals.qmd and exercises/12-confidence-intervals.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Neyman read his paper to the Royal Statistical Society on June 19, 1934, and introduced the term confidence interval. | https://arxiv.org/pdf/2402.10000 | SECONDARY |
| Bowley: "I am not at all sure that the 'confidence' is not a 'confidence trick.'" | https://pmc.ncbi.nlm.nih.gov/articles/PMC4742505/ | SECONDARY (quotes the published discussion) |
| Bowley's objection: the method does not give the chance that the population value lies within the stated limits. | https://pmc.ncbi.nlm.nih.gov/articles/PMC4742505/ | SECONDARY (Morey and others 2016, quoting the discussion of Neyman 1934, p. 609). Checked 2026-12-22. The source does not report Neyman's reply, so the chapter states only what his method can promise. |
| Full theory published in 1937. | https://mathshistory.st-andrews.ac.uk/Biographies/Neyman.html | SECONDARY |
| Median household income, city of Austin, 2024: $90,430, margin of error $2,569 (ACS 1-year, table B19013). | https://api.censusreporter.org/1.0/data/show/latest?table_ids=B19013&geo_ids=16000US4805000,05000US48453 | SECONDARY (mirror of Census Bureau data). Entered in `tools/chapters/ch12.py`; the 95 percent margin is our conversion. Newer data exist: 2025 figures were released on October 29, 2026. |
| ACS margins of error use 90 percent confidence. | https://www2.census.gov/programs-surveys/acs/tech_docs/accuracy/ACS_Accuracy_of_Data_2021.pdf | PRIMARY |
| 1936 poll with more than two million ballots that picked the wrong president. | see `data/sources-02-data-and-samples.md` | as recorded there |
| CONFIDENCE.NORM(alpha, standard_dev, size) returns the margin of error; NORM.S.INV. | https://support.microsoft.com/en-us/office/confidence-norm-function-7cec58a6-85bb-488d-91c3-63828d4fbfd4 | PRIMARY (vendor documentation) |
| MetroBike sample: 500 trips at random from 298,781, September 1, 2025 to May 24, 2026; exclusions. | `datasets/codebooks/bike-trips.md` (City data: https://data.austintexas.gov/d/tyfh-5r8s) | PRIMARY |
| Restaurant file: latest routine inspection per place, December 2023 to November 2026. | `datasets/codebooks/restaurants.md` (City data: https://data.austintexas.gov/d/ecmv-9xxi) | PRIMARY |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The rail ballot poll, the Riverside renters, and the earnings gap in section 2 are scenarios.

## Dataset numbers

- Everything under `ch12.*` in `_variables.yml` is a summary computed by `tools/chapters/ch12.py` from `datasets/restaurants.csv`, `datasets/bike-trips.csv`, and `datasets/bike-population.json` (the true mean of all trips), except the Census figures above. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/12-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Datasets used

- City of Austin, Austin MetroBike Trips (Austin Transportation and Public Works), https://data.austintexas.gov/d/tyfh-5r8s: a random sample, frozen 2026-12-21 in `datasets/bike-trips.xlsx`. PRIMARY.
- City of Austin, Food Establishment Inspection Scores (Austin Public Health), https://data.austintexas.gov/d/ecmv-9xxi: all places at their latest routine inspection, not a random sample. PRIMARY.
