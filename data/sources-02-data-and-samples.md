# Sources for chapters/02-data-and-samples.qmd

One row per claim. Status is PRIMARY (the original document or the official body) or SECONDARY
(a later summary). All pages accessed 2026-12-17. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| UT Austin had 44,556 undergraduate students in fall 2026 (total enrollment 55,172). The constant is in `tools/chapters/ch02.py`. | https://www.utexas.edu/about/facts-and-figures | PRIMARY |
| 1936: The Literary Digest polled about ten million people; about 2.38 million responded; addresses came from its own readers, registered automobile owners and telephone users. | https://en.wikipedia.org/wiki/The_Literary_Digest ; https://en.wikipedia.org/wiki/1936_United_States_presidential_election | SECONDARY |
| The Digest predicted Landon with 57.08 percent and 370 electoral votes (the chapter says "about 57 percent"). | same two Wikipedia pages | SECONDARY |
| Roosevelt won 46 of 48 states and 523 electoral votes; Landon won 8 electoral votes. The popular-vote share is NOT stated in the chapter because the two Wikipedia pages disagree (60.8 and 62.5 percent). | https://en.wikipedia.org/wiki/1936_United_States_presidential_election | SECONDARY |
| George Gallup, with a sample of about 50,000, predicted Roosevelt would win. | https://en.wikipedia.org/wiki/The_Literary_Digest | SECONDARY |
| The magazine ceased publication in 1938. | https://en.wikipedia.org/wiki/The_Literary_Digest | SECONDARY |
| Squire (1988) concluded that both the magazine's sample (list) and its response were biased. "About one ballot in four came back" is arithmetic: 2.38 of 10 million. "The usual explanation is the list" is worded as an attribution. | https://academic.oup.com/poq/article-abstract/52/1/125/1835226 | PRIMARY (abstract, read through a fetch tool, so paraphrased, not quoted) |
| First US census: Census Day was August 2, 1790; the US marshal of each judicial district was responsible, with assistants he appointed; officially ended nine months later; population 3,929,214. | https://www.census.gov/programs-surveys/decennial-census/decade/1790/about-1790.html ; https://census.gov/library/stories/2020/03/who-conducted-the-first-census-1790.html | PRIMARY |
| The Constitution calls for a count every ten years. | https://www.census.gov/programs-surveys/decennial-census/about.html | PRIMARY |
| 2020 Census: resident population 331,449,281 on April 1, 2020. | https://www.census.gov/newsroom/press-releases/2021/2020-census-apportionment-results.html | PRIMARY |
| 2020 Census cost roughly $13.7 billion (GAO, 2023). An earlier GAO report gave about $14.2 billion; the chapter uses the later figure and says "roughly". | https://www.gao.gov/products/GAO-23-105819 | PRIMARY |
| Gallup's typical poll: 1,000 national adults. | https://news.gallup.com/poll/101872/how-does-gallup-polling-work.aspx | PRIMARY |
| Bradley and others, Nature 600, 695-700 (2021): Delphi-Facebook survey, about 250,000 responses per week, overestimated first-dose vaccine uptake by 17 percentage points by May 2021 against a CDC benchmark; Axios-Ipsos, about 1,000 responses, gave reliable estimates; the big survey's estimate was no more accurate than a simple random sample of size 10; "data quality matters far more than data quantity." | https://arxiv.org/abs/2106.05818 (authors' version; the Nature page needs a login) | PRIMARY (abstract, read through a fetch tool; the quotation was re-read on the arXiv abstract page on 2026-12-22 and matches; the wording of the Nature abstract was not checked, so the chapter attributes the quotation to "the authors' own version of the paper") |
| Opening photo caption and alt text: the photographer's description places the photo on Bevo Blvd in Austin before a Texas home playoff game and names the Ferris wheel, the midway game booths and a giant inflatable Bevo. | https://www.flickr.com/photos/56544547@N00/55718018724/ | PRIMARY (the photographer's own description) |
| Excel: COUNTIF counts the cells that meet a criterion; COUNTA counts the cells that are not empty. | https://support.microsoft.com/en-us/office/countif-function-e0de10c6-f885-4e71-abb4-1f464816df34 ; https://support.microsoft.com/en-us/office/counta-function-7dc98875-d5c1-46f1-9a82-53f3219e2509 | PRIMARY (vendor documentation) |

## Made up, and labelled as made up in the chapter

- The tailgate poll (40 people asked, 34 say "a lot"): computed and asserted in `tools/chapters/ch02.py`.
- The campus in the interactive (400 students, 120 who care a lot; 150 at the tailgate, 105 of whom care a lot): constants in `widgets/02-sample-picker.js`.
- Every study in Spot the mistake, Check yourself and the practice set.
- The influencer poll, apartment reviews and group chat in section 2 are scenarios with no real figures.

## Datasets used (summaries only; see `external-data/README.md`)

Computed in `tools/chapters/ch02.py`.
- Austin Music Census: Austin Arts, Culture, Music, and Entertainment. (n.d.). 2022 Music Census Details [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 (https://data.austintexas.gov/d/an3p-3yqx). Frozen copy in `datasets/music-census.xlsx`; codebook in `datasets/codebooks/music-census.md`. Self-selected online survey. PRIMARY.
- MetroBike trips: Austin Transportation and Public Works. (n.d.). Austin MetroBike Trips [Data set]. Same portal, retrieved December 21, 2026 (https://data.austintexas.gov/d/tyfh-5r8s). Random sample of 500 of 298,781 trips; see `datasets/codebooks/bike-trips.md`. PRIMARY.
- Terms for both: City of Austin Open Data terms of use (https://data.austintexas.gov/stories/s/ranj-cccq).
- Healthyhorns: University Health Services, UT Austin (2024). Healthyhorns Issues Brief: Mental Health. ACHA-NCHA III, fall 2023, n = 2,478 UT students (https://healthyhorns.utexas.edu/docs/). "Received services in the last year": 29.7 percent of undergraduates, 41.2 percent of graduate students. Terms: no license stated; published percentages are quoted with a citation only. PRIMARY. UT enrollment (44,556 undergraduates, 55,172 in all) is from fall 2026 (https://www.utexas.edu/about/facts-and-figures, accessed 2026-12-17), three years after the survey, so the comparison is approximate; no fall-2023 enrollment figure is given. PRIMARY.

## Cut because it could not be sourced

- Abraham Wald and the returning bombers: the pages that could be opened document his work on aircraft
  damage but not the popular anecdote (armor where the holes are not). The AMS column that examines the
  legend returned an error. Not used.
- Roosevelt's share of the popular vote (sources disagree); club lists as a Literary Digest source;
  Household Pulse survey sizes; any claim that the 1790 count was thought to be an undercount.

Note (2026-12-17 review): the 1790 count is written "about 3.9 million" because Census Bureau pages differ (3,929,214 on the marshals history page; 3,929,625 on the "About the decennial census" page).
