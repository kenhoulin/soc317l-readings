# SOC 317L readings site

A Quarto website of course readings, interactives and practice sets. It is
published publicly, so never put email addresses, student data or answer keys
for graded work in this folder.

Requirements: Quarto (1.9 or later) and Python 3. No other packages.

## Build and check

```
quarto render              # runs tools/compute.py first, then builds _site/
python tools/check_site.py # scans _site/ for problems; exit code 1 on failure
quarto preview             # live preview while writing
```

`check_site.py` reports: images without alt text, pages without a language,
broken internal links and anchors, unresolved `{{< var >}}` shortcodes, and the
strings "TODO" or "coming soon" on any page that is not a stub chapter, and any
`.csv`, `.tsv`, `.xls` or `.xlsx` file in `_site/` that is not one of the
Excel files in `datasets/`, and missing or blank PDFs (see below). It also reports: a `file:` link inside a PDF, images in the
text with no alt text, alt text over 400 characters or equal to the caption, a table inside a question's legend, unlabeled quiz
controls, duplicate ids, link text used for two targets on one page or that names nothing ("here", "Download the file"), a
table whose top-left header cell is empty, and a numeric Check yourself item that neither says how to round nor says
"Give the exact value."

## Explain before you show

Never present a figure, table, widget, formula or term before the sentence that says what it is and what to look for.

In section 6 of a chapter (Try it yourself) the order is fixed: what you will see, what to try, the widget, what you should have noticed (see `chapters/_template.qmd`).

## PDF download of every page

Every chapter and practice-set page has a "Download this page as PDF" icon at the top right. Authors do nothing per page.

- `filters/pdf-link.lua` adds the link to the HTML.
- `tools/make_pdfs.py` runs automatically after `quarto render` (see `post-render` in `_quarto.yml`). It prints each page in
  `_site/chapters` and `_site/exercises` with headless Chrome, Chromium or Edge to `<name>.pdf` beside the page,
  using the `@media print` rules in `print.css` (Letter size, one column, no navigation, page numbers and chapter title in the footer).
- `tools/print-prepare.js` changes only the copy used to make the PDF. It replaces interactive widgets with links to the
  chapter, moves "Spot the mistake" explanations to the end, and expands the remaining `<details>` sections in place.
  The PDF ends with the answers and explanations for "Check yourself".
- Browser lookup: environment variable `SOC317_BROWSER` (path), then PATH, then the usual install folders. With no browser a
  local render prints a warning and builds the site without PDFs (and `check_site.py` then skips the PDF checks); when the
  environment variable `CI` is set (GitHub Actions sets it) a missing browser or a failed PDF fails the build.
- A page is reprinted only when its HTML, `print.css`, `print-prepare.js` or `make_pdfs.py` is newer than its PDF.
- To put the real site address on the printed widget notes, add `site-url:` under `website:` in `_quarto.yml`.
- `check_site.py` fails if a chapter or exercise page has no PDF link, or (when PDFs were built) no PDF of at least 10 KB.

## Start from what students care about

This is the first rule of the site. Do not start from a statistics outline and look for an
example to fit. Start from something a UT student already cares about, then find the statistics
inside it.

**Where to look first**

- **Longhorn football and game days:** tickets, tailgates, attendance, scores, the walk to the stadium.
- **Other sports:** volleyball, basketball, baseball, softball, intramurals, the gym.
- **West Campus and housing:** rent, roommates, distance to class, moving every August.
- **Going out:** parties, Sixth Street, Rainey, what a night costs, how late people stay out.
- **Live music:** festivals, small venues, who actually goes, what a ticket costs.
- **Spotify and listening:** minutes a day, top artists, the end-of-year summary.
- **Influencers and social media:** followers, screen time, what goes viral, sponsored posts.
- **Austin:** traffic, heat, tacos, Barton Springs, the cost of living.
- **Everyday student life:** sleep, jobs, money, dating, group chats, registration.

**Make the whole chapter local,** not only the opening. The story, the worked example, the
check-yourself questions and the practice set should all live in the same place and sound like
this campus.

**Keep it true.** Local color must never become invented fact.

- Real numbers come from the public Austin files in `datasets/` (see Data and privacy) through `{{{< var >}}}`. The site never uses class data.
- Any real-world number (a rent figure, an attendance count, a streaming total) must come from
  a file in `data/` with its source and date recorded in `data/README.md`. Never write one from
  memory.
- When there is no data, make it a scenario: "Suppose a venue on Red River sells...". Do not
  label it made up: the home page says once that data without a named source are made up.
- Public teams, places and artists are fine to name. Do not write about private individuals,
  and do not attribute made-up facts to real people.

## Opening image

Every chapter has one image right after the `.story` box in section 1.

- **Fit the scene, and vary the kind.** Show what the story is about: a screen (a registration page, a spreadsheet, a group chat), an object (a coin, a sink of dishes), an indoor shot, a place. It should not always be an outdoor photo. Check the chapters on either side.
- **Photos** are openly licensed (CC BY, CC BY-SA, CC0 or public domain), saved in `images/photos/NN-name.jpg` (under about 350 KB), credited in the chapter's Sources and in `images/photos/CREDITS.md`.
- **Screenshots** show no names, EIDs, emails or other personal details. If the real screen needs a login, draw a mock-up and say "illustration" in the caption.
- **Shape:** landscape, about 3:2, never taller than 4:3, shown at full text width (no `width`). Crop tall photos.
- **Caption and alt text:** the caption says what it is, without claiming a photo shows the exact scene if it does not.

## Add a chapter

1. Copy `chapters/_template.qmd` to `chapters/NN-short-name.qmd`. The number matches the lecture order.
2. Keep the ten sections in the template order.
3. Add the file to the sidebar in `_quarto.yml`. Give it numbered text that matches the page title (`text: "7. Hypotheses"`), and number its practice set with an "a" (`text: "7a. Hypotheses: practice set"`), in the sidebar and in the "Practice sets" menu. Stubs already exist for every topic: replace the stub's content instead of creating a new file, and remove its `.stub-note` block.
4. Copy `exercises/_template.qmd` for the practice set and link it in section 10.
5. Add the opening image (see Opening image). Number every other figure in its caption ("Figure 2. Caption") and refer to it by number.
6. Add the chapter's new terms and symbols to `terms.qmd` (Symbols and terms), under the name the chapter uses.
7. Run `quarto render` and `python tools/check_site.py`.

See `chapters/00-template-demo.qmd` for a complete example. It stays in the repository but is not published.

## Numbers come from code

No statistic may be typed into prose. `tools/compute.py` reads `data/sample.csv`
and the external datasets (see Data and privacy) and writes `_variables.yml` (generated, do not edit) before every render.
Insert values with a shortcode:

```
The mean is {{< var sleep.mean >}} hours (n = {{< var n >}}).
```

Section 5 (How to do it in Excel) uses small files of 150 rows at most (194 for the campus ZIP code), each a subset or a random sample of a full file
(`datasets/NAME-small.xlsx`; see `SMALL_N` in `tools/prepare_austin.py`). Their numbers are under `chNN.sm.*`, and
Section 4 keeps the full-file numbers. `check_site.py` fails if an Excel section or a practice set links a longer file
(`MAX_STUDENT_ROWS`, `ROW_CAP_EXCEPTIONS`), or if an Excel file in `datasets/` lacks its `.csv` or its codebook.
`prepare_austin.py` leaves an Excel file untouched when its cells have not changed, so a rebuild shows only real changes in git.

To add a number, compute it in `tools/compute.py`, add it to the `out`
dictionary, render, and use `{{< var name >}}`. Shortcodes do not work inside
backtick code; for a formula in a table write `<code>{{< var formula.mean >}}</code>`.
To prove it works, change a value in the CSV and re-render.

## Write a check-yourself block

Use a fenced div. An inner `.explain` div holds the explanation, shown after
the student checks. The filter `filters/check.lua` builds the widget and
`filters/check-yourself.js` makes it work in the browser. Nothing is sent
anywhere. The answer key is in the page source, so use these for practice only,
never for graded work.

Multiple choice (`answer` is the 1-based position of the right option):

```
::: {.check type="mc" answer="2"}
Question text?

- Wrong option
- Right option

::: {.explain}
Why.
:::
:::
```

True or false: `::: {.check type="tf" answer="true"}` with no list.

For a numeric question, use a block such as `::: {.check type="num" answer="5.03" tolerance="0.005"}` with no list.
State how to round in the question. The grader includes the tolerance endpoints. Use at most half a unit in the
last requested place (0.05 for one decimal, 0.005 for two, 0.0005 for three). The site checker flags larger tolerances.
For an exact answer, set `tolerance="0"` and write "Give the exact value."

## Interactives

Put a vanilla JS file (and optional CSS) in `widgets/`, and load it from the
chapter with a relative path, as the demo chapter does. Files in `widgets/` are
copied to the site automatically (see `resources` in `_quarto.yml`). Every
widget needs keyboard operation and a text description. Do not load scripts
from a CDN. The Unit 3 widgets share `widgets/unit3-common.js` and
`widgets/unit3-widgets.css`: load both with the chapter's own script.

## Data and privacy

No class data, ever. The readings use public data from the City of Austin, hosted in `datasets/`.

- **`datasets/`** holds small, frozen Austin files (`.xlsx` with a Codebook sheet, `.csv`), a codebook for each in
  `datasets/codebooks/`, and an index in `datasets/README.md`. The site page `datasets.qmd` ("Data and codebooks") offers
  the Excel files and shows every codebook. The City's terms allow free use and ask for credit.
- **Never edit these files by hand.** `tools/prepare_austin.py` makes all of them, and `datasets.qmd`, from the raw downloads in
  `../external-data/austin/raw/` (outside this repository). It needs pandas and openpyxl and is run by hand, not during the build.
  It removes what could identify people (race, gender, exact crash dates and places). Keep files small: only the columns the
  chapters use, and a random sample or daily totals when the source is large.
- **Vary the data.** No dataset runs through the whole site. `AUSTIN` in `tools/compute.py` lists the keys: `food`, `dogs`,
  `pets`, `hoods`, `music`, `trips`, `days`, `crash`, `years`, `daysample`, `pairs`, `breeds`, `health`.

  | Chapter | Data |
  |---|---|
  | 1, 11 | Restaurant inspections |
  | 2 | Music Census, Healthyhorns, bike trips |
  | 3 | Music Census |
  | 4, 7, 10 | Adopted dogs (10 also uses the dogs and cats sample) |
  | 5 | Music Census, neighborhoods, bike trips, crashes |
  | 6, 8 | Neighborhoods |
  | 9, 12 | Restaurant inspections, bike trips |
  | 13, 14 | Bike days (random sample), restaurant inspection pairs |
  | 15 | Dogs by breed label |
  | 16 | Neighborhoods |
  | 17 | Crashes by year |
  | 18 | Neighborhood heat and health, bike days (random sample) |
  | 19 | Bike trips, Music Census |

- **Side examples** stay outside the repository in `../external-data/` (or the folder named by `SOC317_EXTERNAL_DIR`) and are never
  hosted: the Music & Mental Health survey (CC0; figures may plot points), the Columbia speed-dating experiment (summaries only, no
  license), and the UT Healthyhorns briefs (published percentages with a citation).
- **Say what kind of data it is.** The Music Census is made of volunteers. Shelter, inspection, and crash files are complete records
  of a period. The bike trips are a true random sample, and `datasets/bike-population.json` holds the true values. In the
  neighborhood file one row is a census tract, not a person.
- `tools/compute.py` writes summaries to `_variables.yml`; chapter numbers live in `tools/chapters/chNN.py` (see its README).
  `python tools/compute.py --only 07` runs one chapter and lists shortcodes with no value.
- `src.KEY.cite`, `.n`, `.url`, `.short`, `.file` and `.last` (last Excel row) describe each dataset for the "About the data" callout.
- `_variables.yml` is committed. On GitHub's build server the external folder does not exist, so `compute.py` prints a notice and
  leaves it unchanged. To update the numbers, run `quarto render` on your own computer, look at `_variables.yml`, then commit it.
- `check_site.py` fails if `_site/` holds any data file other than the ones in `datasets/`.

### Saved progress

- Stored in the browser's `localStorage` under the key `soc317-progress`: check-yourself answers, chapters marked read, per-practice-set scores, and the last page and scroll position. Browser-only; nothing is sent anywhere, no cookies.
- Code: `site-progress.html` (helper `window.SOC317Progress`, mark-as-read, sidebar marks, continue link, reset) and `filters/check-yourself.js` (answers). If storage is blocked, the buttons are not shown.
- Anyone sharing the same browser profile can see saved answers. Reopening a page rechecks saved submissions and updates the score if an answer key or tolerance changed.
- Each answer is keyed `<chapters|exercises>/<name>|<hash of the question text>` (leading number removed, whitespace collapsed; repeats get `|2`, `|3`). Editing a question's text drops its saved answer; renumbering does not.

## Formulas: colored and explained piece by piece

Every formula follows the five steps in `chapters/_template.qmd`, section 3: say it in words,
show it in color, explain how the pieces work together, put in the numbers one line at a time,
say what it tells you. Never "read it aloud" symbol by symbol. Explain generously: the order of
the operations and why each is there, a tiny example by hand, what happens when one piece
changes, and the units of the answer.

Color a piece of a formula with `\term{a}{...}` (keys a to e, five palette colors), and show the
same piece in the text with `[s]{.term .term-a}`:

```
::: {.formula}
$$\term{a}{SE} = \frac{\term{b}{s}}{\sqrt{\term{c}{n}}}$$

- [SE]{.term .term-a} is the **standard error** ...
- [s]{.term .term-b} is the **standard deviation** ...
- [n]{.term .term-c} is the **sample size** ...
:::
```

`filters/formula.lua` turns this into native MathML with colored pieces. It writes each name in its `NAMES` table (SE, SD, MS,
SS, df, between, within, total) as one token, so a screen reader says the name and does not spell it: add a new multi-letter
name there. It also copies the "Step 1. In words." sentence into the `alttext` of the first formula in the block that follows. Nothing is loaded from
outside the site. Rules: always explain every colored piece in the list (color must never be the
only cue); do not use `\boxed` in a formula that uses `\term`; take numbers from `{{{< var >}}}`.

## Boxes: Why, History, Fun fact, Watch out, Remember

Five box styles break up the text. Write them as fenced divs and start each with a `###`
heading that names the box type in words ("Why ...?", "History: ...", "Fun fact: ...",
"Watch out: ...", "Remember: ..."), so the type is never shown by color alone. Because the title
is a real heading, the box is listed in "On this page" and can be linked to.

**Boxes go at the end of the section.** Never put a box in the middle of a numbered (`##`)
section. The section's own text runs without interruption, and its boxes follow after the last
paragraph, just before the next `##` heading, in the order their topics came up. A box must
make sense where it sits: name the table or subsection it refers to instead of writing "above"
or "below". If the text needs a point to be understood, put that point in the text, not in a box.

**One story per section.** A numbered section holds at most one History or Fun fact box. A second
one moves to another section where it fits, or is cut. Order at the end of a section: Remember
first, then Why and Watch out, and the History or Fun fact box last.

**Say why it matters.** Every chapter motivates its topic before teaching it. Section 2 opens
with a short subsection on why a student would want to know this: two or three situations they
are already in where the idea changes a decision, and what later topics it makes possible. The
review section repeats the point in one bullet. The lecture deck does the same near the start.

**Section 1 sets the scene.** Its heading is never a generic label such as "A story to start".
Give it a short title that places the reader in this chapter's story: a time and a place, or
the moment itself ("Sunday night in West Campus"). The other sections keep their fixed titles.

**Section order.** Fixed for every chapter: 1 story, 2 idea, 3 formula, 4 worked example,
5 how to do it in Excel, 6 try it yourself, 7 key ideas in review, 8 spot the mistake,
9 check yourself, 10 practice set. Excel comes right after the worked example, so the review,
the mistakes and Check yourself may all use it. If an earlier section must name an Excel
function, point ahead to section 5.

**Key ideas in review.** Every chapter has a section 7, "Key ideas in review", directly before
Check yourself: a short summary in bullets with the key terms in bold, each pointing back to
its section. No new material. Open with one plain sentence ("Here is a summary"), worded differently from
the other chapters.

**Spot the mistake.** Every chapter has a section 8, "Spot the mistake", between the review and
Check yourself: four to six mistakes students are likely to make, each a short wrong answer, ending "Can you spot the mistake?", with the explanation hidden in a
`<details>` element inside a `::: {.spot}` div (click or press Enter to reveal). In the PDF the
explanations are collected under "Spot the mistake: answers" at the end.

```
::: {.box .why}
### Why is the mean a balance point?

Plain-language answer.
:::
```

Use `.box .history`, `.box .funfact`, `.box .watchout` or `.box .remember` for the others.

**Boxes earn their place.** Before writing a box, ask whether a college student would find it
interesting. Fewer boxes, each told properly: a History box is a real story of 150 to 220 words
with people, a setting and a point that connects to the concept, never a two-line fact.
One-line trivia is cut or folded into a sentence of the text. Aim for no more than about eight
boxes in a chapter.

- **Why:** answers a question a curious student would really ask about a formula detail.
- **History** and **Fun fact:** a story, not a fact. Every claim needs a source recorded in
  `data/sources-NN-short-name.md` as a table of claim, source URL and PRIMARY or SECONDARY.
  Word the claim no more strongly than the source, and say so when figures differ.
- **Watch out:** a common mistake and its correct reading.
- **Remember:** a callback to earlier material (see the next rule).
- Numbers inside boxes follow the same rule as everywhere: anything computed from a dataset or a data file uses `{{{< var >}}}`. Small hand-worked examples that the reader can check by eye (such as the list 1, 2, 3, 6, 8) may be typed.

**Call back to earlier material.** From the second chapter on, each chapter and practice set
reminds students of earlier concepts it builds on, with a short "Remember" box or sentence and a
link back.

See `chapters/_template.qmd` for one example of each, and `chapters/04-center-spread.qmd` for use in a chapter.

## Themes and layout

- **Light and dark.** `_quarto.yml` lists two themes: light is `custom.scss` + `custom-components.scss`, dark is `custom-dark.scss` + `custom-components.scss`. Dark is the default (it is listed first, and `respect-user-color-scheme` is false). The navbar has a labelled switch ("Light mode" / "Dark mode"; the label is added in `site-ui-body.html`) and the choice is remembered. PDFs are always light: `tools/print-prepare.js` switches the page to light before printing.
- **Colors are variables.** Every component color (boxes, term colors `.term-a` to `.term-e`, formulas, quiz, widgets) is a CSS custom property such as `--box-why-bg` or `--term-a`. Light values are in `custom.scss`, dark values in `custom-dark.scss`. When you add a component, add its colors to both files, and use `var(--name, light-fallback)` in any other css file. Aim for 7:1 contrast for text (never below 4.5:1) and 3:1 for borders.
- **Hide the menu.** A "Hide menu" button (in the top bar, desktop widths only) shows or hides the left sidebar. The menu is hidden by default (the button then reads "Show menu") and the reader's choice is remembered. The code is in `site-ui-head.html` (restores the choice before the page paints) and `site-ui-body.html` (button and reading-progress bar).
- **Tables.** `filters/tables.lua` adds `scope` to header cells, makes a short text first column into row headers, and wraps each table in a focusable scroll region for narrow screens. Give every table a label in its top-left header cell. The filter is registered with `at: post-quarto` in `_quarto.yml`: run earlier, Quarto drops the header attributes of plain tables.
- **Printing from the browser.** `print.css` repeats the light theme variables inside `@media print`, so a page printed from the dark theme is readable. When a light color changes in `custom.scss`, change it there too.
- **PDFs stay light.** `tools/make_pdfs.py` forces the light theme, and `print.css` hides the buttons and the progress bar.

## Publishing

`.github/workflows/publish.yml` renders the site, runs the checks and deploys it with GitHub's Pages actions on every push to `main`. In the repository
settings, set Pages > Source to "GitHub Actions" once.
