# Sources for chapters/01-why-statistics.qmd

One row per claim. Status is PRIMARY (the original document) or SECONDARY (a later summary).
All pages accessed 2026-12-17. Re-verify a figure before relying on it elsewhere.

| Claim | Source URL | Status |
|---|---|---|
| Du Bois: a temporary one-year appointment at Penn as "assistant instructor"; "28-year-old Du Bois"; he and his wife "moved in the summer of 1896 into a one-room apartment at 700 Lombard St. in the Seventh Ward" (the box's "moved into ... the ward"); study began Aug. 1, 1896 and was completed Dec. 31, 1897; canvassing door to door; interviews lasted from 10 minutes to an hour; "prepared six different questionnaires" (family, individual, home, street, organization and institution, house servant); Penn gave "little support", no office on campus, no contact with students. | https://penntoday.upenn.edu/news/times-and-life-web-du-bois-penn | SECONDARY (the university's own later account; the text says "by Penn's own later account") |
| "With his only appointed assistant, Isabel Eaton"; "Du Bois and Eaton were able to collect more than 5,000 personal interviews"; fieldwork "between August 1896 and December 1897"; a "door-to-door examination" of the Seventh Ward; "Du Bois and his wife moved into the 7th ward"; published in 1899; commissioned by the University of Pennsylvania; "was the first sociological case study of a black community in the United States". | https://en.wikipedia.org/wiki/The_Philadelphia_Negro | SECONDARY. The text says "is described as the first". SOURCES DIFFER: Penn Today calls Du Bois a "one-man research team" who "visited and spoke with at least 5,000 people" and does not mention Eaton; the box follows Wikipedia (Du Bois with Eaton, more than 5,000 interviews) and does not use "one-man". |
| Mata v. Avianca, Inc., 22-cv-1461 (PKC), S.D.N.Y., Opinion and Order on Sanctions, dated June 22, 2023 (read in full text): Peter LoDuca, Steven A. Schwartz and the law firm Levidow, Levidow & Oberman "submitted non-existent judicial opinions with fake quotes and citations created by the artificial intelligence tool ChatGPT"; one cited case was "Varghese v. China Southern Airlines Co., Ltd."; Mr. Schwartz stated that he asked ChatGPT whether Varghese was a real case and it responded that it "does indeed exist" and was available on Westlaw and LexisNexis; "A penalty of $5,000 is jointly and severally imposed on Respondents"; "nothing inherently improper about using a reliable artificial intelligence tool for assistance", but attorneys must ensure the accuracy of their filings. | https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_3.pdf | PRIMARY (the court's order). The lawyers' names are in the source but not printed in the chapter. |
| Mata v. Avianca: plaintiff Roberto Mata; United States District Court for the Southern District of New York. | https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc. | SECONDARY. Its phrase "fictitious airlines" is wrong (the order lists invented cases against real airlines) and is not used. |
| Ziemann, Eren and El-Osta (2016), "Gene name errors are widespread in the scientific literature", Genome Biology: 35,175 supplementary Excel files from 18 journals, 2005 to 2015; gene lists in 3,597 papers; 704 of them (19.6 percent of the papers with gene lists in Excel files, which is how the text words it) had gene name errors; SEPT2 converted to "2-Sep" and MARCH1 to "1-Mar". | https://pmc.ncbi.nlm.nih.gov/articles/PMC4994289/ | PRIMARY (PubMed Central copy of the article) |
| In 2020 it was reported that the HUGO Gene Nomenclature Committee had renamed 27 human genes over the past year; SEPT1 is now SEPTIN1 and MARCH1 is now MARCHF1. | https://www.engadget.com/scientists-rename-genes-due-to-excel-151748790.html (Aug. 6, 2020, relaying The Verge) | SECONDARY. The HGNC paper and The Verge article could not be opened; the text says "it was reported". |
| Excel AVERAGE: empty cells, text and logical values in a range are ignored; cells with the value zero are included. | https://support.microsoft.com/en-us/office/average-function-047bac88-d466-426c-a32b-8f33eb960cf6 | PRIMARY (vendor documentation) |

## Made up, and labelled as made up in the text

- The West Campus building of nine beds, its rents (950, 1,000, 1,050, 1,100, 1,100, 1,150, 1,200, 1,250
  and 3,800 dollars), "your" rent of 1,150 dollars, the leasing office's ad and the chatbot's answer.
  The arithmetic is computed and asserted in `tools/chapters/ch01.py`; the widget
  `widgets/01-claim-builder.js` holds the same list.
- Every number in sections 8 and 9 and in the practice set.
- The three students in the sample data sheet in section 5.

## Datasets used (summaries only; see `external-data/README.md`)

Computed in `tools/chapters/ch01.py`: counts, means, medians and percentages of the Sleep Study (`AverageSleep` and related columns). Two percentages near the end are UT's own published figures (Healthyhorns Sleep brief, page 1).
- Sleep Study: Onyper, S. V., Thacher, P. V., Gilbert, J. W., & Gradess, S. G. (2012). Class start times, sleep, and academic performance in college. *Chronobiology International*, 29(3), 318-335. Data via Lock, Lock, Lock Morgan, Lock & Lock, *Statistics: Unlocking the Power of Data* (https://www.lock5stat.com/datasets3e/SleepStudy.csv). 253 students, 27 variables. Terms: Lock5Data package license GPL-2, no separate terms on the rows; students download it themselves, the site links and never re-hosts. Only the authors' affiliation is confirmed (Department of Psychology, St. Lawrence University); where the students were enrolled and the collection years are not, so the site does not state them. PRIMARY.
- Healthyhorns: University Health Services, UT Austin (2024). Healthyhorns Issues Brief: [topic]. ACHA-NCHA III, fall 2023, n = 2,478 UT students (https://healthyhorns.utexas.edu/docs/). Terms: no license stated; published percentages are quoted with a citation only. PRIMARY.

## Looked for and not used

- A definition of AI "confabulation" from NIST AI 600-1: the PDF could not be opened, so it is not cited.
- A Microsoft warning against using the COPILOT function for calculations: the Microsoft page that was
  opened contains no such warning, so no such claim is made.
- General statements in the text that an AI chatbot can state false things confidently rest on the
  Mata v. Avianca order above, not on a separate source.
- Mistake 5 in section 8 (a club of 40 members, cells B2 to B41) is a separate made-up example and does
  not describe any dataset. Sleep Study numbers in sections 5 and 7 come from `ch01.sl`.
