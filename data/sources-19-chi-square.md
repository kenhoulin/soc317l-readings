# Sources for chapters/19-chi-square.qmd and exercises/19-chi-square.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Weldon: 26,306 throws of 12 dice, fives and sixes 33.77 percent of the time, reported to Galton in 1894. Pearson (1900): p of about 0.000016, and the hollowed dots. Labby (2009): a machine, 33.43 percent; on the six faces, chi-square of 25.0 and p of 0.00014, with ones (0.1686) and sixes (0.1688) the most common. | https://www.gwern.net/doc/statistics/probability/2009-labby.pdf | PRIMARY for Labby; SECONDARY for Weldon and Pearson |
| Pearson published the chi-square test in 1900. | https://en.wikipedia.org/wiki/Pearson%27s_chi-squared_test | SECONDARY |
| *Titanic* passengers carried and saved: first class 325 and 203, second 285 and 118, third 706 and 178. | https://www.titanicinquiry.org/BOTInq/BOTReport/botRepSaved.php | PRIMARY (transcription) |
| The inquiry's finding that third-class passengers were not treated unfairly, and its reasons. | https://www.titanicinquiry.org/BOTInq/BOTReport/botRep3rdClass.php | PRIMARY (transcription) |
| CHISQ.TEST(actual, expected) returns the p-value. Expected counts of at least 5. | https://support.microsoft.com/en-us/office/chisq-test-function-2e8a7861-b14a-4985-aa93-fb88de3f260f | PRIMARY (vendor documentation) |
| CHISQ.DIST.RT, and both functions in Google Sheets. | https://support.microsoft.com/en-us/office/chisq-dist-rt-function-dc4832e8-ed2b-49ae-8d7c-b28d5804c0f2, https://support.google.com/docs/answer/9386207, https://support.google.com/docs/answer/7003199 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- What the band and the audience say in section 1 is a scene.
- Labby also tested the six faces and found a small bias. The box reports both results: the count of fives and sixes, the one that Weldon made, and the test on all six faces.
- Weldon's work on crabs and shrimps is general knowledge.
- Chi-square for the *Titanic* table (about 133) is our calculation from the inquiry's counts.
- The music survey is voluntary. The chapter says that the result describes those who answered.

## Dataset numbers

- Everything under `ch19.*` in `_variables.yml` is a summary computed by `tools/chapters/ch19.py` from `datasets/bike-trips.csv`, `datasets/bike-days.csv` (the average number of trips on all weekdays and weekend days), and `datasets/music-census.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/19-*.svg` are drawn by the same script. Original work for this course.

## Datasets used

- City of Austin, Austin MetroBike Trips (Austin Transportation and Public Works), https://data.austintexas.gov/d/tyfh-5r8s: a random sample of 500 trips, frozen in `datasets/bike-trips.xlsx`. PRIMARY.
- City of Austin, 2022 Music Census Details (Austin Arts, Culture, Music, and Entertainment), https://data.austintexas.gov/d/an3p-3yqx: frozen in `datasets/music-census.xlsx`. PRIMARY.
