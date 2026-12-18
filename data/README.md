# Data

`sample.csv` is **synthetic data**. It was generated at random for the demo chapter and for
testing the site. It describes no real students and means nothing. If you change it, keep the
column names, or update `tools/compute.py` and the chapters that use them.

Columns: `id`, `sleep_hours`, `work_hours`, `commute_min`, `class_year`
(categorical), `housing` (categorical).

## Real data is not here

The site uses no class data. Public datasets are kept outside this repository, in `../external-data/`,
and `tools/compute.py` writes only summary numbers to `_variables.yml`. Never copy a data file into
this folder. See "Data and privacy" in the main `README.md`.
