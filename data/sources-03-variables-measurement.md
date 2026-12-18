# Sources for chapters/03-variables-measurement.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All sources accessed 2026-12-17. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| The four levels (nominal, ordinal, interval, ratio) and the statistics suited to each (nominal: number of cases, mode; ordinal: median, percentiles; interval: mean, standard deviation; ratio: coefficient of variation; the list is cumulative) come from S. S. Stevens, "On the Theory of Scales of Measurement," Science, June 7, 1946, vol. 103, no. 2684, pp. 677-680 (four pages). | https://faculty.ucmerced.edu/jvevea/classes/290_21/readings/week%208/Stevens%201946.pdf (scan of the article, read page by page) ; https://www.jstor.org/stable/1671815 | PRIMARY |
| History box, section 2: a committee of the British Association for the Advancement of Science was appointed in 1932 to represent Section A (Mathematical and Physical Sciences) and Section J (Psychology); the question was whether it is possible to measure human sensation; it debated for seven years; a 1938 interim report had one member complaining that his colleagues "came out by that same door as they went in" and the committee asked to continue for another year; final report 1940; 19 members whose views ranged between two extremes; one member held that a law relating sensation intensity to stimulus intensity is meaningless until a meaning is given to addition as applied to sensation; the argument centered on the sone scale of loudness from Stevens and Davis, Hearing (1938); Stevens was Director, Psycho-Acoustic Laboratory, Harvard University; he wrote that the real issue is the meaning of measurement. | same Stevens 1946 scan, p. 677 | PRIMARY (Stevens's own account of the committee) |
| Stevens's example of a nominal scale is the numbering of football players (used in the widget's jersey card and the "numbers that are only labels" case; the chapter does not quote it). | same Stevens 1946 scan, p. 678 | PRIMARY |
| General background on the typology and on the fact that many researchers average ordinal scales (the "judgment call" wording for 1 to 5 scales). | https://en.wikipedia.org/wiki/Level_of_measurement | SECONDARY |
| History box, section 4: Frederic M. Lord (Educational Testing Service), "On the Statistical Treatment of Football Numbers," The American Psychologist, 1953, vol. 8, pp. 750-751. Professor X taught that test scores are ordinal and cannot be added; computed means behind a locked door; nervous breakdown; retired; the university gave him the "football numbers" concession with cloth numbers and a vending machine; the freshman team bought 1,600 numbers and complained they were too low, the sophomores were laughing at them; the numbers in the machine had been tampered with; the statistician added all the numbers put into the machine and divided: population mean 54.3; freshmen's mean 50.3; "The numbers don't know that"; he concluded it was highly implausible that the freshmen's numbers were a random sample. | https://faculty.ucmerced.edu/jvevea/classes/290_21/readings/week%208/Lord%201953.pdf (scan, read in full) ; https://www.ets.org/research/policy_research_reports/publications/article/1953/jezc.html | PRIMARY |
| A reply to Lord appeared in the same journal: Edward M. Bennett (Tufts College), "On the Statistical Mistreatment of Index Numbers," The American Psychologist, p. 264. | https://faculty.ucmerced.edu/jvevea/classes/290_21/readings/week%208/Bennett%201954.pdf (scan, first page read) | PRIMARY for the reply and the journal. The year 1954 ("the next year" in the chapter) is not printed on the scanned page; it rests on the file name and a search listing: SECONDARY. |
| A re-analysis was published in 2009: A. Zand Scholten and D. Borsboom, "A reanalysis of Lord's statistical treatment of football numbers," Journal of Mathematical Psychology 53(2), 69-75. | https://dare.uva.nl/id/30d6d876-a59c-4a17-8691-21860d021c77 | SECONDARY (library record with abstract) |
| Why box, section 3: Fahrenheit to Celsius is (F - 32) / 1.8; water freezes at 0 degrees Celsius and 32 degrees Fahrenheit; 0 K is commonly called absolute zero; 0 degrees Celsius is 273.15 K. The worked numbers (50 and 100 degrees Fahrenheit and their Celsius and kelvin values and ratios) are arithmetic, computed and asserted in tools/chapters/ch03.py. | https://www.nist.gov/pml/owm/si-units-temperature | PRIMARY (NIST) |
| Excel COUNTIF: syntax COUNTIF(range, criteria); text criteria in quotation marks; a criterion can be a number like 32 or a comparison like ">32"; criteria are not case sensitive; leading or trailing spaces in the data cause wrong counts. | https://support.microsoft.com/en-us/office/countif-function-e0de10c6-f885-4e71-abb4-1f464816df34 | PRIMARY (vendor documentation) |
| Excel COUNTA counts the cells in a range that are not empty. | https://support.microsoft.com/en-us/office/counta-function-7dc98875-d5c1-46f1-9a82-53f3219e2509 | PRIMARY (vendor documentation) |
| Excel ISNUMBER returns TRUE when the value is a number; ISTEXT returns TRUE when the value is text. | https://support.microsoft.com/en-us/office/is-functions-0f2d7971-6019-40a0-a171-f2d869135665 | PRIMARY (vendor documentation) |
| Numbers formatted as text are left-aligned instead of right-aligned in the cell, may show a small green triangle in the upper-left corner, and can cause problems with calculations. | https://support.microsoft.com/en-US/excel/fix-text-formatted-numbers-by-applying-a-number-format | PRIMARY (vendor documentation) |
| COUNTIF exists in Google Sheets with the syntax COUNTIF(range, criterion). | https://support.google.com/docs/answer/3093480?hl=en | PRIMARY (vendor documentation) |
| The variable names, answer choices and level of measurement used in the chapter (Sleep Study columns such as `LarkOwl`, `AlcoholUse`, `ClassYear`; Music & Mental Health columns such as `Anxiety`, `Fav genre`, `Primary streaming service`). | The two datasets listed under "Datasets used" below | PRIMARY (the data files) |

## Notes

- Coverage follows the legacy deck "SOC 317L 3 Basic Concepts 2": variables, levels of measurement, the
  clarification cases (binned hours, a count with an open top), information and one-way convertibility,
  the two principles (mutually exclusive, collectively exhaustive), independent and dependent variables,
  reliability and validity. The deck teaches three levels (nominal, ordinal, interval/ratio); the chapter
  teaches four and says the course usually groups the last two, as chapter 04 does.
- Discrete and continuous is NOT in the legacy deck. It was added as a short subsection at the request of
  the chapter brief.
- Made up, and labelled so in the text: the seven football answers in section 3, the eight-row sheet in
  section 5, every Spot the mistake, Check yourself and practice-set scenario, the rating-site, music-app
  and apartment-survey situations in section 2, the bathroom and gym scales. Their arithmetic is computed
  and asserted in tools/chapters/ch03.py.
- Dataset numbers (counts of variables per level and the summaries of the sleep and music variables) are computed in tools/chapters/ch03.py as counts, percents, medians and means only.
- Cut for lack of a source, or not used: the origin of the word "nominal"; any claim about how people
  misjudge their own screen time; how Excel sorts text; Likert's name and its pronunciation.
- Images: none. The legacy deck's reliability and validity target image (Nevit Dilmen) was not used.

## Datasets used (summaries only; see `external-data/README.md`)

Used in `tools/chapters/ch03.py`.
- Sleep Study: Onyper, S. V., Thacher, P. V., Gilbert, J. W., & Gradess, S. G. (2012). Class start times, sleep, and academic performance in college. *Chronobiology International*, 29(3), 318-335. Data via Lock, Lock, Lock Morgan, Lock & Lock, *Statistics: Unlocking the Power of Data* (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students, 27 variables. Terms: Lock5Data package license GPL-2, no separate terms on the rows; students download it themselves, the site links and never re-hosts. Only the authors' affiliation is confirmed (Department of Psychology, St. Lawrence University); where the students were enrolled and the collection years are not, so the site does not state them. PRIMARY.
- Music & Mental Health: Rasgaitis, C. (2022). Music & Mental Health Survey Results. Kaggle (https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results; OpenML dataset 46348 is a copy). 736 respondents, 33 variables. Terms: CC0 Public Domain. Self-selected online sample (Reddit, Discord, posters), not students, any age. PRIMARY.

