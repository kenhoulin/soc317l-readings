# Sources for chapters/14-effect-size.qmd and exercises/14-effect-size.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Cohen's rules of thumb (0.2, 0.5, 0.8), and his warning that they are for use when there is no better basis. | https://bpb-us-w2.wpmucdn.com/sites.gsu.edu/dist/2/9558/files/2023/03/Cohen-on-small-medium-and-large-effect-sizes.pdf | SECONDARY (a memo that quotes the 1988 book) |
| Cohen's examples of girls' heights at different ages. | https://www.physport.org/recommendations/Entry.cfm?ID=93385 | SECONDARY |
| Facebook, January 11 to 18, 2012: 689,003 users; posts with positive or negative words were sometimes left out; d from 0.001 to 0.02; the authors argue that small effects matter at that scale. | https://pmc.ncbi.nlm.nih.gov/articles/PMC4066473 | PRIMARY |
| The journal's Editorial Expression of Concern about consent. | https://pmc.ncbi.nlm.nih.gov/articles/PMC4115552 | PRIMARY |
| Physicians' Health Study: 22,071 male doctors, aspirin every other day or placebo, aspirin arm stopped early. | https://phs.bwh.harvard.edu/phs1.htm | PRIMARY |
| First published count: 104 and 189 heart attacks, r = .034, r squared = .0011. (The final report has 139 and 239. Do not mix the two.) | https://www.gwern.net/doc/statistics/decision/1990-rosenthal.pdf | PRIMARY for r; SECONDARY for the counts |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- The fox app and its advertisement are a drawing made for this chapter. The app does not exist.
- "Medical advice about aspirin has changed since then" is general knowledge, given so that nobody reads the story as advice.
- That the aspirin study ran in the 1980s and that neither the doctors nor the researchers knew who took which pill is general knowledge about the Physicians' Health Study.
- Cohen's words "an operation fraught with many dangers" are quoted from his book as reproduced in the Georgia State University memo listed above.

## Dataset numbers

- Everything under `ch14.*` in `_variables.yml` is a summary computed by `tools/chapters/ch14.py` from `datasets/pets-sample.csv`, `datasets/bike-day-sample.csv`, `datasets/restaurants.csv`, and `datasets/inspection-pairs.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/14-*.svg` are drawn by the same script. `images/14-ad.svg`, the opening image, is original work for this course.

## Datasets used

- City of Austin, Austin Animal Center Outcomes (Austin Animal Services), https://data.austintexas.gov/d/gsvs-ypi7: 500 adopted dogs and 500 adopted cats drawn at random, frozen in `datasets/pets-sample.xlsx`. PRIMARY.
- City of Austin, Austin MetroBike Trips (Austin Transportation and Public Works), https://data.austintexas.gov/d/tyfh-5r8s: see `data/sources-13-t-test.md`. PRIMARY.
- City of Austin, Food Establishment Inspection Scores: the latest inspection of each place (`datasets/restaurants.xlsx`) and the last two (`datasets/inspection-pairs.xlsx`); see `data/sources-13-t-test.md`. PRIMARY.
