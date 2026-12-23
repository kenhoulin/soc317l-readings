# Sources for chapters/16-correlation-inference.qmd and exercises/16-correlation-inference.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Vigen's site: 25,237 variables and 636,906,169 correlations, "data dredging." | https://www.tylervigen.com/spurious-correlations | PRIMARY |
| The Nicolas Cage and swimming pool chart: r of about 0.67 over 11 years. | https://www.thenationalnews.com/uae/nicolas-cage-movies-linked-to-drownings-and-other-spurious-correlations-1.450759 | SECONDARY (the original chart is no longer on the site) |
| Desmond in Milwaukee, 2008 and 2009: a trailer park, a rooming house, eight families. | https://en.wikipedia.org/wiki/Evicted:_Poverty_and_Profit_in_the_American_City | SECONDARY |
| *Evicted* won the 2017 Pulitzer Prize for General Nonfiction. | https://en.wikipedia.org/wiki/Matthew_Desmond | SECONDARY |
| The Eviction Lab opened its national database in 2018. "We've been designing housing policy in the dark." | https://paw.princeton.edu/article/sociology-studying-life-edge | SECONDARY |
| Nearly 83 million records. | https://nlihc.org/resource/national-database-evictions-released | SECONDARY |
| CORREL ignores blanks and text in its ranges. | https://support.microsoft.com/en-us/office/correl-function-995dcef7-0c0a-4bed-a3fb-239d7b68ca92 | PRIMARY (vendor documentation) |
| CORREL in Google Sheets. | https://support.google.com/docs/answer/3093990 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The rules of thumb for weak, moderate, and strong are the ones in Chapter 6.
- Leaving out the tracts near campus is our decision. The rule (share of residents aged 18 to 24) is stated in the chapter and coded in `tools/chapters/ch16.py`. Both results are reported.
- That many students have help with the rent is general knowledge, offered as a possible explanation.
- Cheese consumption and the popularity of first names are examples of variables seen on Vigen's site. The mix of variables there changes.

## Dataset numbers

- Everything under `ch16.*` in `_variables.yml` is a summary computed by `tools/chapters/ch16.py` from `datasets/neighborhoods.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/16-*.svg` are drawn by the same script. Original work for this course. The samples in `16-luck.svg` are simulated with a fixed seed.

## Datasets used

- City of Austin, Levers of Economic Mobility Index, 2026 release (Austin Equity and Inclusion), https://data.austintexas.gov/d/q7j6-qjnj: frozen in `datasets/neighborhoods.xlsx`. All tracts, not a random sample. PRIMARY.
