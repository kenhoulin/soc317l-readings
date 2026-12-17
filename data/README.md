# Data

`sample.csv` is **synthetic placeholder data**. It was generated at random for
testing the site. It describes no real students and means nothing.

It will be replaced by the real class survey (anonymized) once the survey has
been collected. When you replace it, keep the column names, or update
`tools/compute.py` and the chapters that use them.

Columns: `id`, `sleep_hours`, `work_hours`, `commute_min`, `class_year`
(categorical), `housing` (categorical).

## Class survey data is not here

The class survey is anonymous but row-level, so it is kept outside this repository, in
`../survey/data/` (`class_survey.csv`, or `class_survey_placeholder.csv` while the survey is
open; the placeholder is made up). `tools/compute.py` reads it and writes only summary numbers
to `_variables.yml`. Never copy a class data file into this folder. See "Data and privacy" in
the main `README.md`.
