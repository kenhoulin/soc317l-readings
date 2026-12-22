# Sources for chapters/06-correlation-describing.qmd and exercises/06-correlation-describing.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages were accessed on 2026-12-17. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Galton's paper "Co-relations and their Measurement, chiefly from Anthropometric Data", received by the Royal Society on December 5, 1888 (Proceedings of the Royal Society of London 45, 135-145). | https://galton.org/essays/1880-1889/galton-1888-co-relations-royal-soc/galton_corr.html | PRIMARY |
| Its definition: two organs are co-related "when the variation of the one is accompanied on the average by more or less variation of the other, and in the same direction"; a person with a very long arm "would usually have a very long leg". | same Galton URL | PRIMARY |
| Data "obtained at my anthropometric laboratory at South Kensington"; about 350 adult men ("The exact number of 350 is not preserved throughout"; one table is headed 348 adult males); measurements included head length, head breadth, stature, left middle finger, left cubit and height of right knee. | same Galton URL | PRIMARY. The chapter says "about 350". |
| Galton restated measurements in units of their own spread (his Q, the probable error), "a universal unit applicable to the most varied measurements"; r "measures the closeness of correlation"; r for stature and cubit about 0.8. | same Galton URL | PRIMARY. The online copy's table of r values is partly garbled, so the chapter quotes only the stature and cubit value and says "about". |
| "Cubit" glossed as forearm. | https://en.wikipedia.org/wiki/Francis_Galton ("After examining forearm and height measurements, Galton independently rediscovered the concept of correlation in 1888") | SECONDARY |
| Galton was Charles Darwin's half-cousin. In 1884 he ran an anthropometric laboratory at the International Health Exhibition, where people were measured after paying an admission fee (height, weight, eyesight, grip strength and more); 9,337 respondents. | https://en.wikipedia.org/wiki/Francis_Galton | SECONDARY. The chapter says "more than nine thousand". |
| Pearson's r "was developed by Karl Pearson from a related idea introduced by Francis Galton in the 1880s"; the formula had been published earlier by Auguste Bravais. | https://en.wikipedia.org/wiki/Pearson_correlation_coefficient | SECONDARY. The year for Bravais differs between sources: 1844 in this article, 1846 in Wikipedia's Francis Galton article. The chapter says "in the 1840s". |
| r is always between -1 and 1; it has no units; it does not change under changes of location and scale of either variable. | https://en.wikipedia.org/wiki/Pearson_correlation_coefficient | SECONDARY (also shown by arithmetic in the chapter and asserted in tools/chapters/ch06.py) |
| Messerli (2012), New England Journal of Medicine: across 23 countries, chocolate consumption per capita and Nobel laureates per 10 million people, r = 0.791; Switzerland highest on both; Sweden an outlier with more than twice as many laureates as expected; excluding Sweden r = 0.862; the author notes the reverse direction (high cognitive function may stimulate chocolate consumption); the Stockholm-based committee offered as an explanation for Sweden. | https://pmc.ncbi.nlm.nih.gov/articles/PMC3544694 (open-access commentary that reports the paper's figures) | SECONDARY. The NEJM paper itself was not read (paywalled; PubMed page 23050509 would not load). The first name "Franz" comes from a web search result for the PubMed record. The "rich country" third variable is our own guess and is labelled as such in the text. |
| Anscombe's quartet (in the fourth set, ten of the eleven points share x = 8 and one has x = 19): Francis Anscombe, 1973, "Graphs in Statistical Analysis", The American Statistician 27(1), 17-21; four datasets of eleven points; mean of x 9, mean of y 7.50, correlation 0.816; the four pictures (linear with scatter, curve, line with one outlier, one high-leverage point with no relationship among the rest); written to counter the view that "numerical calculations are exact, but graphs are rough". | https://en.wikipedia.org/wiki/Anscombe%27s_quartet | SECONDARY |
| Excel CORREL: syntax CORREL(array1, array2); text, logical values and empty cells are ignored, cells with zero are included; #N/A when the two arrays have different numbers of data points; #DIV/0! when an array is empty or a standard deviation is zero. | https://support.microsoft.com/en-us/office/correl-function-995dcef7-0c0a-4bed-a3fb-239d7b68ca92 | PRIMARY (vendor documentation) |
| Excel scatter chart: select the data; Insert tab, "Insert Scatter (X, Y) or Bubble Chart", pick a type under Scatter (hover to see its name); the first column is plotted on the horizontal axis; axis titles from Chart Design, Add Chart Element, Axis Titles. | https://support.microsoft.com/en-us/office/present-your-data-in-a-scatter-chart-or-a-line-chart-4570a80f-599a-4d6b-a155-104a9018b86e | PRIMARY (vendor documentation, Windows procedure). Menu names differ a little between Excel versions. |
| Google Sheets has a CORREL function that "Calculates r, the Pearson product-moment correlation coefficient of a dataset". | https://support.google.com/docs/answer/3093990 | PRIMARY (vendor documentation) |

## Not sourced, and how the chapter handles it

- Ice cream sales and crime: used as an imagined city ("Picture a city where..."), the standard classroom illustration from
  the legacy lecture deck (deck 6, slide 12). No figure or real-world finding is claimed.
- Breakfast and GPA, football games and GPA, sleep and screen time, coffee and focus, shirts and games, distance and rent:
  all written as scenarios ("Suppose", "made-up", "you suspect"). No real-world finding is claimed.
- The rule of thumb for strength is the course's rule, from the instructor's legacy deck (deck 6, slide 20: values between
  -0.4 and 0.4 are weak or no correlation), as now used by lecture deck 6 and Lab 4: size of r below 0.40 "weak or none",
  0.40 to 0.60 "moderate", above 0.60 "strong". It is applied to r rounded to two decimals (0.60 is moderate, 0.61 is
  strong), and the chapter says the words are not sharp lines. One function, `strength()` in `tools/chapters/ch06.py`,
  produces every strength word for dataset numbers and figure labels; typed words for made-up values are asserted there.

## Made-up teaching data (arithmetic, not claims)

- The five friends (0, 1, 2, 3, 4 nights; 30, 40, 80, 60, 140 dollars), the coffee list, the lists in Spot the mistake,
  Check yourself and the practice set: every typed number is checked by `assert` in `tools/chapters/ch06.py`.
- Practice question 12 uses the seven pairs from the legacy deck's last slide (deck 6, slide 34) with a made-up story.
- The figures `images/06-*.svg` are drawn by `tools/chapters/ch06.py`. Original work for this course; no outside image is used.
  `06-direction.svg`, `06-main-scatter.svg` and `06-pairs.svg` plot individual Sleep Study students (no names or other identifiers);
  the others use made-up numbers or summaries.

## Dataset numbers

- Everything under `ch06.main` and the other `ch06.*` groups in `_variables.yml` is a summary (count, mean, standard deviation, sum of products, correlation, group means) computed by `tools/chapters/ch06.py`. No single answer is listed; the three figures named above plot individual points.

## Datasets used (summaries only; see `external-data/README.md`)

Used in `tools/chapters/ch06.py`.
- Sleep Study: Onyper, S. V., Thacher, P. V., Gilbert, J. W., & Gradess, S. G. (2012). Class start times, sleep, and academic performance in college. *Chronobiology International*, 29(3), 318-335. Data via Lock, Lock, Lock Morgan, Lock & Lock, *Statistics: Unlocking the Power of Data* (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students, 27 variables. Terms: Lock5Data package license GPL-2, no separate terms on the rows; students download it themselves, the site links and never re-hosts. Only the authors' affiliation is confirmed (Department of Psychology, St. Lawrence University); where the students were enrolled and the collection years are not, so the site does not state them. PRIMARY.
- Music & Mental Health: Rasgaitis, C. (2022). Music & Mental Health Survey Results. Kaggle (https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results; OpenML dataset 46348 is a copy). 736 respondents, 33 variables. Terms: CC0 Public Domain. Self-selected online sample (Reddit, Discord, posters), not students, any age. PRIMARY.
- Speed dating: Fisman, R., Iyengar, S. S., Kamenica, E., & Simonson, I. (2006). Gender differences in mate selection: Evidence from a speed dating experiment. *Quarterly Journal of Economics*, 121(2), 673-697 (data: http://www.stat.columbia.edu/~gelman/arm/examples/speed.dating/). 8,378 dates, 2002-2004. Terms: no license found, so summaries only on the site. PRIMARY.

