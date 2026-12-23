# Sources for chapters/04-center-spread.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| 1907, Galton, "Vox Populi" in Nature. West of England Fat Stock and Poultry Exhibition at Plymouth; sixpence for a numbered card to guess an ox's weight after slaughter and dressing; prizes for the best guesses; guessers included butchers and farmers and others going on hearsay. | https://galton.org/cgi-bin/searchImages/search/essays/pages/galton-1907-vox-populi_1.htm | PRIMARY |
| 13 cards defective, 787 left; Galton called it a test of popular judgment "in these democratic days"; average competitor about as fit to judge the ox as the average voter to judge political issues; he chose the middle guess on the principle of "one vote, one value"; median 1,207 lb, dressed weight 1,198 lb, 9 lb (under 1 percent) too high. | same Galton URL | PRIMARY. Later re-analyses differ by a pound or two on some figures. |
| A 2014 re-analysis of Galton's notes by Kenneth Wallis reports the mean of the guesses was closer still. | https://arxiv.org/abs/1410.3989 | SECONDARY (later finding, flagged as such in the text) |
| Daniels, 1952, "The 'Average Man'?": 4,063 Air Force flying personnel, ten body dimensions used in clothing design, "approximately average" (about the middle 30 percent); 1,055 average in height, 302 of those also in chest size, 143 also in sleeve length, none by the tenth; "a misleading and illusory concept"; advised designing for the range of people. Author: First Lieutenant Gilbert S. Daniels, Aero Medical Laboratory, Wright Air Development Center. | https://archive.org/stream/DTIC_AD0010203/DTIC_AD0010203_djvu.txt ; https://apps.dtic.mil/sti/tr/pdf/AD0010203.pdf | PRIMARY |
| Quetelet's 1835 book Sur l'homme proposed l'homme moyen, the average man, with real people as deviations from it. | https://en.wikipedia.org/wiki/Adolphe_Quetelet | SECONDARY |
| Quetelet devised the height-and-weight ratio that Ancel Keys named the "body mass index" in 1972; Keys thought it suited populations, not individuals. | https://en.wikipedia.org/wiki/Body_mass_index | SECONDARY |
| Gosset joined Guinness in Dublin as a chemist in 1899; studied in Pearson's laboratory 1906 to 1907; published "The probable error of a mean" in Biometrika in 1908 as "Student"; Guinness did not allow staff to publish under their own names or mention the brewery or beer. | https://mathshistory.st-andrews.ac.uk/Biographies/Gosset/ ; https://en.wikipedia.org/wiki/William_Sealy_Gosset | SECONDARY |
| Small samples (sometimes as few as three measurements) were Gosset's problem at Guinness. | https://en.wikipedia.org/wiki/William_Sealy_Gosset | SECONDARY |
| Hand simulation: height and finger length of 3,000 prisoners on 3,000 pieces of cardboard, shuffled and dealt into 750 samples of four. | https://web.mit.edu/r/current/lib/R/library/datasets/html/crimtab.html (quotes the 1908 paper) | SECONDARY (quotes a primary) |
| Gosset himself divided by n; in 1912 Fisher wrote to him about dividing by one less; more than 150 letters followed; Gosset reportedly said "Fisher would have discovered it all anyway." | https://en.wikipedia.org/wiki/Student%27s_t-distribution | SECONDARY. "Reportedly" is kept in the text. |
| Dividing by n - 1 is called Bessel's correction, after Friedrich Bessel (no year stated); Gauss was using it by 1823. | https://mathworld.wolfram.com/BesselsCorrection.html ; https://en.wikipedia.org/wiki/Bessel%27s_correction | SECONDARY. The 1823 date rests on one secondary source (MathWorld). |
| The billionaire-in-a-bar joke is folklore with no known author; earliest print version found by word historian Barry Popik is a 2003 online post. The story's numbers (nine customers with $50,000, one with $1 billion) are hypothetical, computed in tools/compute.py. | https://barrypopik.com/blog/bill_gates_walks_into_a_bar | SECONDARY (blog) |
| Excel: STDEV.S divides by n - 1 (sample); STDEV.P divides by n (population). | https://support.microsoft.com/en-us/office/stdev-s-function-7d69cf97-0c1f-4acf-be27-f3e83904cc23 ; https://support.microsoft.com/en-us/office/stdev-p-function-6e917c05-31a0-496f-ade7-4f4e7462f285 | PRIMARY (vendor documentation) |
| Excel: MODE.SNGL returns the most frequent value and #N/A when no value repeats. For ties, the value that comes first in the list was returned in a test run in Excel (2026-12-23). | https://support.microsoft.com/en-us/excel/functions/mode-sngl-function | PRIMARY (vendor documentation; tie rule tested) |

## Notes

- Deleted from the chapter (no longer claimed): Pearson 1894 "standard deviation", Fisher 1918 "variance".
- The n versus n - 1 simulation (population 0, 2, 4; nine samples of two with replacement) is
  arithmetic, not a historical claim. It is computed and asserted in `tools/compute.py`.

## Datasets used (summaries only in the chapter)

Computed in `tools/chapters/ch04.py`.
- Austin Animal Center Outcomes (dog adoptions): Austin Animal Services, City of Austin Open Data Portal (https://data.austintexas.gov/d/gsvs-ypi7), retrieved 2026-12-21. 4,246 rows in `datasets/adopted-dogs.xlsx`; codebook `datasets/codebooks/adopted-dogs.md`. Complete records of a period, not a random sample. PRIMARY. (days in the shelter, coat color)
- 2022 Austin Music Census: Austin Arts, Culture, Music, and Entertainment, 2022 Music Census Details, City of Austin Open Data Portal (https://data.austintexas.gov/d/an3p-3yqx), retrieved 2026-12-21. `datasets/music-census.xlsx`. Volunteers, not a random sample. PRIMARY. (plans to stay)
- Music & Mental Health: Rasgaitis, C. (2022). Music & Mental Health Survey Results. Kaggle (https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results; OpenML dataset 46348 is a copy). 736 respondents, 33 variables. Terms: CC0 Public Domain. Self-selected online sample (Reddit, Discord, posters), not students, any age. PRIMARY. (the BPM example)

