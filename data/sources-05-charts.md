# Sources for chapters/05-charts.qmd and exercises/05-charts.qmd

One row per claim. Status is PRIMARY (the original document or the vendor's own documentation) or
SECONDARY (a later summary). All pages were accessed on 2026-12-17. Re-verify a figure before
relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| William Playfair: born 1759 in Scotland; brothers John (a distinguished Edinburgh mathematics professor) and James (an architect); apprenticed to Andrew Meikle, "the inventor of the threshing machine"; then draftsman and personal assistant to James Watt at Boulton and Watt in Birmingham. | https://en.wikipedia.org/wiki/William_Playfair | SECONDARY |
| Playfair's other roles include silversmith, banker, land speculator, journalist and "blackmailer" (the text says "by some accounts"); he was in Paris at the storming of the Bastille; the bank he founded with partners failed; he was imprisoned for debt in the Fleet Prison. | https://en.wikipedia.org/wiki/William_Playfair | SECONDARY |
| The Commercial and Political Atlas (1786) "contained 43 time-series plots and one bar chart, a form apparently introduced in this work"; its subtitle gives the subject as the commerce, revenues, expenditure and debts of England; Scotland's data were not available as a series, so one year was drawn as bars for 17 trading partners (34 bars, so two for each partner); "apparently" the first bar chart (the hedge is kept in the text). | https://en.wikipedia.org/wiki/William_Playfair | SECONDARY |
| The Statistical Breviary (1801) introduced the pie chart, showing the proportions of the Ottoman Empire in Europe, Africa and Asia; Playfair argued that charts communicate better than tables. | https://en.wikipedia.org/wiki/William_Playfair | SECONDARY |
| Darrell Huff, How to Lie with Statistics, 1954, New York (W. W. Norton), 142 pages, illustrated by Irving Geis, who later became best known for drawings of molecules; Huff was a journalist with no formal training in statistics; editor of Better Homes and Gardens and Liberty before turning to full-time freelance writing in 1946. | https://en.wikipedia.org/wiki/How_to_Lie_with_Statistics ; https://en.wikipedia.org/wiki/Darrell_Huff | SECONDARY |
| The book describes truncating the bottom of a line or bar chart, and pictures of one-dimensional quantities drawn as two- or three-dimensional objects. | https://en.wikipedia.org/wiki/How_to_Lie_with_Statistics | SECONDARY |
| "One of the best-selling statistics books in history"; sales figures differ: more than half a million English copies by 2005 (Steele) and more than 1.5 million (Reinhart). Both are given in the text. | https://en.wikipedia.org/wiki/How_to_Lie_with_Statistics | SECONDARY. The two figures disagree; the text says so. |
| A truncated graph has an axis that does not start at 0 and can make a small change look important; in a 3D pie chart the slices closer to the reader appear larger; a pictogram scaled in both directions makes a difference appear squared. | https://en.wikipedia.org/wiki/Misleading_graph | SECONDARY |
| "There is no 'best' number of bins, and different bin sizes can reveal different features of the data"; the square-root choice (square root of the number of values, rounded up); bins are adjacent and usually of equal size; histograms are sometimes confused with bar charts. | https://en.wikipedia.org/wiki/Histogram | SECONDARY |
| Excel histogram: Insert tab, Insert Statistic Chart, Histogram; bins set by right-clicking the horizontal axis, Format Axis, Axis Options, Bin width; the automatic width uses Scott's normal reference rule. | https://support.microsoft.com/en-us/office/create-a-histogram-85680173-064b-4024-b39d-80f17ff2f4e8 | PRIMARY (vendor documentation) |
| Excel histogram axis labels: a parenthesis means the value is excluded and a square bracket means it is included. | https://www.microsoft.com/en-us/microsoft-365/blog/?p=162701 (Microsoft 365 blog, 18 August 2015) | PRIMARY (vendor blog) |
| Excel: select the data, Insert tab, Recommended Charts, pick a chart, OK; on a Mac choose the chart type on the Insert tab; Mac chart titles through Chart Design, Add Chart Element; a column chart shows categories on the horizontal axis and values on the vertical axis. | https://support.microsoft.com/en-us/office/create-a-chart-from-start-to-finish-0baf399e-dd61-4e18-8a73-b3fd5d5680c2 | PRIMARY (vendor documentation) |
| Chart Elements button, then Chart Title or Axis Titles, then type the text. | https://support.microsoft.com/en-us/word/present-data-in-a-chart | PRIMARY (vendor documentation; the page is written for Office charts in Word for Windows, which use the same chart tools) |
| Vertical axis: select it, Format Axis pane, Axis Options, type a number in the Minimum box. | https://support.microsoft.com/en-us/office/change-the-scale-of-the-vertical-value-axis-in-a-chart | PRIMARY (vendor documentation; read through a search summary, the page itself was not opened) |
| COUNTIF(range, criteria) counts the cells in a range that meet one condition. | https://support.microsoft.com/en-gb/office/countif-function-e0de10c6-f885-4e71-abb4-1f464816df34 | PRIMARY (vendor documentation; read through a search summary) |
| Google Sheets: select cells, Insert, Chart; chart type under Setup; titles under Customize, Chart and axis titles. | https://support.google.com/docs/answer/63824 | PRIMARY (vendor documentation) |
| Google Sheets histogram: bucket size under Customize, Histogram. | https://support.google.com/docs/answer/9146867 | PRIMARY (vendor documentation) |

## Notes

- Made up, and labelled so in the text and in each chart title: the flyer and its rents ($1,180 and
  $1,240, axis from $1,160), the eight lease years, the 50 friends and where they watched the game, the
  seven friends (from chapter 04), the 20 walking times, the three shape histograms, the 100 taco
  orders, the 12 friends in the scatterplot, the ticket squares, and every number in sections 8 and 9
  and in the practice set. They are defined and checked with assertions in `tools/chapters/ch05.py`.
- Dataset numbers (sections 3, 4 and 5) are summaries computed in `tools/chapters/ch05.py`: category counts, histogram bin
  counts, n, mean, median, and the smallest and largest values (needed for the bin arithmetic). No dot plot or scatterplot of real rows is drawn.
- Not verified in Excel itself: the exact wording of menus on a Mac, and how the histogram chart
  labels its first bin. The text relies on the Microsoft pages above. Check the steps of section 5
  once in the Lab 3 workbook.
- Removed after review: any statement of WHICH edge an Excel histogram chart includes. The rule on the
  Microsoft page belongs to the Analysis ToolPak Histogram tool, not to the Insert > Statistic Chart
  histogram that section 5 teaches. The chapter now only tells students to read the bracket labels.
  Also removed: that Huff studied sociology (not on his Wikipedia page), the word "scoundrel" and the
  claim that Playfair "invented" the bar chart (the page says "apparently introduced"; it also notes
  earlier bar-like drawings, Priestley's 1765 timelines and a 14th-century work attributed to Oresme).
- Cut for lack of a source read in this session: the term "gee-whiz graph" (Huff), the name of the
  person who proposed the "lie factor", any claim from perception research about pies versus bars
  (the chapter shows the effect in Figure 6 instead of citing it), and the claim that Excel starts
  its first histogram bin at the smallest value.
- "Temperature of 0 degrees Fahrenheit is an interval variable with an arbitrary zero" is the
  standard textbook example of an interval scale, not a sourced historical claim.

## Datasets used (summaries only; see `external-data/README.md`)

Used in `tools/chapters/ch05.py` (the streaming-service chart is from Music & Mental Health).
- Sleep Study: Onyper, S. V., Thacher, P. V., Gilbert, J. W., & Gradess, S. G. (2012). Class start times, sleep, and academic performance in college. *Chronobiology International*, 29(3), 318-335. Data via Lock, Lock, Lock Morgan, Lock & Lock, *Statistics: Unlocking the Power of Data* (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students, 27 variables. Terms: Lock5Data package license GPL-2, no separate terms on the rows; students download it themselves, the site links and never re-hosts. Only the authors' affiliation is confirmed (Department of Psychology, St. Lawrence University); where the students were enrolled and the collection years are not, so the site does not state them. PRIMARY.
- Music & Mental Health: Rasgaitis, C. (2022). Music & Mental Health Survey Results. Kaggle (https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results; OpenML dataset 46348 is a copy). 736 respondents, 33 variables. Terms: CC0 Public Domain. Self-selected online sample (Reddit, Discord, posters), not students, any age. PRIMARY.

