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

## Add a chapter

1. Copy `chapters/_template.qmd` to `chapters/NN-short-name.qmd`. The number matches the lecture order.
2. Keep the seven sections in the template order.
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
