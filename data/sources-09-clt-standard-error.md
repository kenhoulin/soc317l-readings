# Sources for chapters/09-clt-standard-error.qmd and exercises/09-clt-standard-error.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-21. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Trial of the Pyx: the allowance grew in proportion to the number of coins; de Moivre's equation (1730) came "almost 600 years" after the trials began by Wainer's count (1150); heavy coins could have been collected and recast. | https://sites.stat.washington.edu/people/peter/498.Sp16/Equation.pdf | SECONDARY (Wainer 2007). His own guinea arithmetic contains errors and is not repeated. He documents no theft, and the chapter says so. |
| Start date of the trials is disputed. | https://en.wikipedia.org/wiki/Trial_of_the_Pyx | SECONDARY |
| Small schools: over-represented among both the best and the worst schools; Gates Foundation spending ($1.7 billion covered education projects of all kinds); 1,662 Pennsylvania schools, with the smallest 3 percent holding 12 percent of the top 50 and 18 percent of the bottom 50 in fifth-grade reading; larger schools better in eleventh grade; the foundation's move away from the strategy in 2005. | https://sites.stat.washington.edu/people/peter/498.Sp16/Equation.pdf | SECONDARY |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.

## Dataset numbers

- Everything under `ch09.*` in `_variables.yml` that comes from a dataset is a summary computed by `tools/chapters/ch09.py` from `datasets/restaurants.csv`, `datasets/bike-trips.csv`, and `datasets/bike-population.json`. Typed numbers in hand-worked examples and in the practice set are checked by `assert` in the same file.
- The figures `images/09-*.svg` are drawn by the same script. Original work for this course; no outside image is used.

## Datasets used (see `datasets/codebooks/`)

- Austin Public Health. Food Establishment Inspection Scores. City of Austin, Texas Open Data Portal, https://data.austintexas.gov/d/ecmv-9xxi. Retrieved December 21, 2026. PRIMARY.
- Austin Transportation and Public Works. Austin MetroBike Trips. City of Austin, Texas Open Data Portal, https://data.austintexas.gov/d/tyfh-5r8s. Retrieved December 21, 2026. PRIMARY.
