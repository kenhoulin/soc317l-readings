# Data

`sample.csv` is **synthetic data**. It was generated at random for the demo chapter and for
testing the site. It describes no real students and means nothing. If you change it, keep the
column names, or update `tools/compute.py` and the chapters that use them.

Columns: `id`, `sleep_hours`, `work_hours`, `commute_min`, `class_year`
(categorical), `housing` (categorical).

## Real data is in `../datasets/`

The public Austin files and their codebooks are in `datasets/`. The site uses no class data: never copy a class data file into
this repository. See "Data and privacy" in the main `README.md`.
