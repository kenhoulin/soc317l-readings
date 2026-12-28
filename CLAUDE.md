# Writing Guide for Future Units (SOC 317L Readings Site)

Read [`README.md`](README.md) first for technical and architectural rules (the fixed 10-section order, `{{< var >}}` shortcodes, `filters/formula.lua`, box placement at the end of sections, privacy rules, and `quarto render` + `python tools/check_site.py`).

This file captures the **editorial, pacing, and style standards** established after reviewing and revising Unit 1. Follow these when drafting Units 2 and 3.

---

## 1. Audience & Voice

- **Audience:** UT Austin undergraduates in SOC 317L (Introduction to Social Statistics), mostly sociology and non-STEM majors—many arriving with math anxiety.
- **Voice:** Warm, calm, direct, second-person ("you"), active verbs, zero condescension. Explain ideas in plain English before introducing symbols.
- **Core theme:** Keep reinforcing the student's three jobs in an Excel/AI era—**choose, check, and explain**—while keeping the math approachable.

---

## 2. Length, Pacing & Anti-Repetition

- **Target reading length:** Aim for roughly **3,500–5,500 words** in Sections 1–7 so a chapter genuinely takes **15–20 minutes** to read (plus interactive and practice time).
- **Do not re-explain the same point four times in one chapter.** Teach a concept cleanly once (in Section 2 or Section 3); subsequent sections, boxes, and summaries should *apply* or *reference* it rather than restating the full rationale.
- **Collapse heavy proofs and alternate lecture formulas.** If a chapter includes a step-by-step mathematical proof (like the 9-sample `n − 1` table in Ch 4) or an alternate computational shortcut formula from lecture slides (like the shortcut `r` formula in Ch 6), put it inside a `<details><summary>...</summary>...</details>` block. Keep the main reading flow focused on intuition and interpretation.
- **Keep Section 6 (Interactive) tight.** Preserve the README's *Explain before you show* order, but stay concise:
  - 1-sentence direct opener (never *"In a moment you will see..."*).
  - **What this shows:** 2–3 crisp sentences—do not narrate every UI element.
  - **What to try:** 3–5 focused prompts.
  - The widget markup.
  - Put keyboard/control instructions in a single italicized line *below* the widget (`*Keyboard: ...*`).
  - **What you should have noticed:** 3–4 tight sentences.

---

## 3. Settings, Variety & Sociological Substance

- **Vary the UT Austin settings.** Do not default to a West Campus apartment/couch at night. Rotate across campus and Austin life so commuters, dorm residents, transfer students, and working students all see themselves:
  - PCL, Speedway, Jester, Gregory Gym, the 642/801 CapMetro bus, Guadalupe/the Drag, Barton Springs, South Congress, Riverside/North Campus commutes, student jobs, campus organizations, course registration.
- **Vary Section 2 openings.** Do not start consecutive chapters with the same *"Why spend a chapter on X? Because..."* template.
- **Check adjacent chapters for duplicate scenarios.** Avoid using the same scenario in one chapter's "Spot the mistake" and the next chapter's opening story.
- **Every chapter opens with a scene-setting image**, right after the story. Match it to the story and vary the kind: a screenshot, an object, an indoor shot, or a place, not always an outdoor photo. A chapter is not finished without one. Rules: `README.md`, Opening image.
- **Blend campus life with real sociology.** The site uses no class data. The examples use public Austin data, a different dataset from chapter to chapter, so that students meet several public issues: food safety, housing and heat, musicians' cost of living, street safety, and shelter crowding (see `README.md`, Data and privacy). Weave **1–2 genuine sociological examples** into each chapter (e.g., Austin housing affordability/gentrification, neighborhood income and transit access, first-generation work hours, Texas graduation rates, wage gaps, health disparities, voter turnout). Remember `README.md`'s rule: never invent real-world statistics—either pull from a sourced file in `data/` or clearly frame it as a scenario (*"Suppose a survey of..."*).

---

## 4. US English & Site Consistency

- **US punctuation:** Put periods and commas **inside** quotation marks (`"A lot."`, `"no,"`, `"Chart Title."`).
- **US spelling & UI wording:** Use `labeled` (not `labelled`), `uncheck`/`check` (not `untick`/`tick`), `analyze`, `color`.
- **Oxford comma:** Use the serial comma consistently in lists of three or more (`mean, median, and standard deviation`).
- **Made-up data:** The home page (`index.qmd`, "About the numbers") says once that data without a named source are made up for teaching. Do not repeat it in chapters, figure captions, alt text, or practice sets: no "(made up)", "made-up students", or "The numbers here are invented for practice." Name the source when data are real.
- **Site self-reference:** Call the site **"this site"** or **"these readings"**—never *"this book"*.
- **"About the data" callout (`{{< var src.NAME.cite >}}`):** Section 4 opens with a `.callout-note` titled "About the data" that says who, what, where and when, the sample size, and the citation, using the `src.KEY.*` variables. Then link the file and its codebook by name: `[Download NAME.xlsx](../datasets/NAME.xlsx)` and `[NAME codebook](../datasets.qmd#NAME)`. When a callout covers several datasets, give each its own bullet. Say plainly when a sample is self-selected, and when the rows are places or animals, not people. The site uses no class data.
- **Small files for Excel (150 rows at most).** Section 5 never asks students to open a file with more than 150 rows. The one exception is `restaurants-campus.xlsx`, all 194 places in ZIP code 78705, kept complete so that there is no sampling to explain. A longer dataset gets a small file beside it, made by `tools/prepare_austin.py`. Choose in this order: (1) a complete, meaningful subset that students care about or that Section 4 is about (`music-census-18to24.xlsx`, `restaurants-campus.xlsx`); (2) a subset, then a random sample of it when the subset is still too long (`restaurants-two-zips.xlsx`, `inspection-pairs-small.xlsx`); (3) an aggregate, when the method needs only counts or summaries (the typed table in Chapter 19, `crashes-by-year.xlsx`, `bike-day-sample.xlsx`); (4) a plain random sample (`NAME-small.xlsx`) when no such group exists, when a subset would not resemble Section 4's data, or when the chapter is about random samples. Section 4 keeps the full file, so Section 5's "You get" values come from the small file (`chNN.sm.*` variables) and the text says in a sentence how they compare with Section 4: a different group for a subset, chance for a random sample. In the "About the data" callout, the download link goes to the small file and the codebook link to the full one. When a small file cannot support the method (chi-square with expected counts under 5), have students type Section 4's counts instead.
- **Practice sets (`exercises/NN-*.qmd`):**
  - Always include a `## Before you start` heading above the opening paragraphs.
  - Always end with a `## Next` section linking to the corresponding lab and/or the next chapter.

---

## 5. Accuracy, Consistency & Access

Rules from the December 2026 review of all 19 chapters.

- **Link text names its target.** Never "here," "Download the file," "codebook" alone, or a bare "Wikipedia" (write "Wikipedia: Title").
- **One name per thing.** Use the names on the Symbols and terms page (`terms.qmd`): outlier, two-peaked, neighborhoods (census tracts), surface temperature, benchmark, critical value, research hypothesis, fail to reject. When a chapter adds a term or symbol, add it to `terms.qmd`.
- **Define before use.** Explain a term, symbol, or Excel function where it first appears, or link to the chapter that teaches it.
- **Tested content goes in the text.** Anything a review, a practice set, or a later chapter relies on is in the body, not only in a History or Fun fact box.
- **Two-tailed by default.** A non-directional H₁ gets a two-tailed p, and its research question is worded without a direction.
- **State when a method applies.** Put the condition (equal group sizes for the hand t formula, independent cases, expected counts of at least 5) in the text and in the review.
- **Printed arithmetic reconciles.** When the text shows a chain (a − b = c, pieces adding to a total), print enough decimals for the reader's own arithmetic to match, or say "before rounding."
- **Number formats.** "p = 0.003" in prose; the ".003" style only inside quoted report sentences. Thousands separators in numbers of four or more digits.
- **P-values to three decimals.** Show every p-value to three decimals ("p = 0.003"; "p < 0.001" when smaller). The rule covers p-values only. Never pad an exact value (median 7, 32.2 percent), a count, a given scenario value, or a published figure.
- **Numeric Check yourself items** say how to round ("Round to three decimals." for a p-value) or, when the answer is exact, "Give the exact value." Set the tolerance so only the correctly rounded answer passes (0.0005 for three decimals, 0 for an exact value).
- **Figures.** Number every figure except the opening photo ("Figure 2. Caption") and refer to it by number. Refer to a part of a figure by label, shape, or position, never by color alone. Alt text says what the figure is and what it shows, in under 400 characters.
- **Tables.** Label the top-left header cell. No empty first cells.
- **Test Excel claims.** Run a formula in Excel before saying what it returns. Do not describe Google Sheets behavior without a source.

---

## 6. Quick Pre-Render Checklist

Before committing a new chapter and practice set:

1. Opening scene uses a fresh UT/Austin setting (not duplicating the previous chapter).
2. The story is followed by a scene-setting image that fits it, differs in kind from the chapters on either side, and is credited.
3. No repeated boilerplate openers (*"In a moment you will see..."*, *"Why spend a chapter on..."*).
4. Heavy proofs or alternate lecture formulas are collapsed in `<details>`.
5. At least 1–2 examples connect to broader sociological questions beyond campus lifestyle.
6. US punctuation, US spelling (`labeled`, `uncheck`), Oxford commas, and *"this site"* (not *"this book"*) are consistent. No "made up" or "invented" disclaimers on data.
7. Practice set has `## Before you start` and a forward link in `## Next`.
8. Figures are numbered and referred to by number; alt text is under 400 characters; every table has a labeled first header cell.
9. Links name their target; numeric Check yourself items say how to round; printed arithmetic reconciles.
10. New terms and symbols are on the Symbols and terms page (`terms.qmd`), under the name the chapter uses.
11. Run `quarto render` and `python tools/check_site.py` and confirm `check_site: OK`.
