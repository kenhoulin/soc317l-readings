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
- **"About the data" callout (`{{< var src.NAME.cite >}}`):** Section 4 opens with a `.callout-note` titled "About the data" that says who, what, where and when, the sample size, and the citation, using the `src.KEY.*` variables. Then link the file and its codebook: `[Download the file](../datasets/NAME.xlsx) or read its [codebook](../datasets.qmd#NAME).` Say plainly when a sample is self-selected, and when the rows are places or animals, not people. The site uses no class data.
- **Practice sets (`exercises/NN-*.qmd`):**
  - Always include a `## Before you start` heading above the opening paragraphs.
  - Always end with a `## Next` section linking to the corresponding lab and/or the next chapter.

---

## 5. Quick Pre-Render Checklist

Before committing a new chapter and practice set:

1. Opening scene uses a fresh UT/Austin setting (not duplicating the previous chapter).
2. The story is followed by a scene-setting image that fits it, differs in kind from the chapters on either side, and is credited.
3. No repeated boilerplate openers (*"In a moment you will see..."*, *"Why spend a chapter on..."*).
4. Heavy proofs or alternate lecture formulas are collapsed in `<details>`.
5. At least 1–2 examples connect to broader sociological questions beyond campus lifestyle.
6. US punctuation, US spelling (`labeled`, `uncheck`), Oxford commas, and *"this site"* (not *"this book"*) are consistent. No "made up" or "invented" disclaimers on data.
7. Practice set has `## Before you start` and a forward link in `## Next`.
8. Run `quarto render` and `python tools/check_site.py` and confirm `check_site: OK`.
