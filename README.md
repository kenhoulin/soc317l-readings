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
strings "TODO" or "coming soon" on any page that is not a stub chapter.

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

- Numbers about the class come from the class survey through `{{{< var >}}}`.
- Any real-world number (a rent figure, an attendance count, a streaming total) must come from
  a file in `data/` with its source and date recorded in `data/README.md`. Never write one from
  memory.
- When there is no data, say so and make it a scenario: "Suppose a venue on Red River sells...".
- Public teams, places and artists are fine to name. Do not write about private individuals,
  and do not attribute made-up facts to real people.

## Add a chapter

1. Copy `chapters/_template.qmd` to `chapters/NN-short-name.qmd`. The number matches the lecture order.
2. Keep the eight sections in the template order.
3. Add the file to the sidebar in `_quarto.yml`. Stubs already exist for every topic: replace the stub's content instead of creating a new file, and remove its `.stub-note` block.
4. Copy `exercises/_template.qmd` for the practice set and link it in section 7.
5. Run `quarto render` and `python tools/check_site.py`.

See `chapters/00-template-demo.qmd` for a complete example.

## Numbers come from code

No statistic may be typed into prose. `tools/compute.py` reads `data/sample.csv`
and writes `_variables.yml` (generated, do not edit) before every render.
Insert values with a shortcode:

```
The mean is {{< var sleep.mean >}} hours (n = {{< var n >}}).
```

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

Numeric: `::: {.check type="num" answer="2" tolerance="0.01"}` with no list.
The answer counts as correct if it is within the tolerance.

## Interactives

Put a vanilla JS file (and optional CSS) in `widgets/`, and load it from the
chapter with a relative path, as the demo chapter does. Files in `widgets/` are
copied to the site automatically (see `resources` in `_quarto.yml`). Every
widget needs keyboard operation and a text description. Do not load scripts
from a CDN.

## Data

`data/sample.csv` is synthetic placeholder data (see `data/README.md`). Replace
it with the anonymized class survey and update `tools/compute.py`.

## Formulas: colored and explained piece by piece

Every formula follows the five steps in `chapters/_template.qmd`, section 3: say it in words,
show it in color, read it aloud, put in the numbers one line at a time, say what it tells you.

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

`filters/formula.lua` turns this into native MathML with colored pieces. Nothing is loaded from
outside the site. Rules: always explain every colored piece in the list (color must never be the
only cue); do not use `\boxed` in a formula that uses `\term`; take numbers from `{{{< var >}}}`.

## Publishing

`.github/workflows/publish.yml` renders the site, runs the checks and deploys it with GitHub's Pages actions on every push to `main`. In the repository
settings, set Pages > Source to "GitHub Actions" once.
