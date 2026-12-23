# Sources for chapters/15-anova.qmd and exercises/15-anova.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-22. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Fisher went to Rothamsted in 1919. In 1921 he split the variation of wheat yields into parts. | https://en.wikipedia.org/wiki/Ronald_Fisher | SECONDARY |
| Fisher and Winifred Mackenzie, 1923: potato varieties and manure. | https://en.wikipedia.org/wiki/Winifred_Mackenzie | SECONDARY |
| Snedecor introduced the letter F in 1934 as a tribute, and Fisher was not happy with it. | https://davegiles.blogspot.com/2012/08/whose-f-distribution-was-it.html | SECONDARY |
| 120 dogs, 4 shelters, 16 staff. DNA: 25 dogs had pit bull-type ancestry. Staff together labeled 62. Individual staff found 33 to 75 percent of the DNA-identified dogs. | https://europepmc.org/article/MED/26403955 | PRIMARY (journal abstract) |
| Four of the 16 were veterinarians. | https://www.sciencedaily.com/releases/2016/02/160217140622.htm | SECONDARY |
| A 2021 study sponsored by two pet advocacy organizations: 92 percent of pet-friendly rentals restrict pets by type, number, breed, or weight. | https://habri.org/pressroom/20210719 | PRIMARY (press release of the sponsor) |
| Turning on the Analysis ToolPak on Windows and on a Mac. | https://support.microsoft.com/en-us/excel/load-the-analysis-toolpak-in-excel | PRIMARY (vendor documentation) |
| F.DIST.RT(x, df1, df2) returns the right tail. Same in Google Sheets. | https://support.microsoft.com/en-us/office/f-dist-rt-function-d74cbb00-6017-4ac9-b7d7-6049badc0520 and https://support.google.com/docs/answer/6055799 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- All studies and settings without a named source are scenarios ("Suppose"). No real-world finding is claimed.
- An earlier poster of the breed study says 55 dogs, not 62. The chapter uses the published article.
- Rothamsted's experiments on wheat since the 1840s, and the name of the Bonferroni correction, are general knowledge.
- That Google Sheets has no built-in ToolPak is based on not finding one. Google does not say so.
- That the lead authors of the breed study worked at the University of Florida, and that Rothamsted's old records had not been fully analyzed before Fisher came, are general knowledge.

## Dataset numbers

- Everything under `ch15.*` in `_variables.yml` is a summary computed by `tools/chapters/ch15.py` from `datasets/dog-breeds.csv`. The test statistics and p-values come from `tools/chapters/unit3_stats.py`, which was compared with SciPy. Typed numbers in hand-worked examples, the widget prose, and the practice set are checked by `assert` in the same file.
- The figures `images/15-*.svg` are drawn by the same script. `images/15-lease.svg`, the opening image, is original work for this course.

## Datasets used

- City of Austin, animal shelter intakes and outcomes (Austin Animal Services): 50 adopted dogs drawn at random for each of four breed labels, frozen in `datasets/dog-breeds.xlsx`. The links are in `datasets/codebooks/dog-breeds.md`. PRIMARY.
