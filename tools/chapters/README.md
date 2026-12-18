# Per-chapter numbers

One file per chapter: `chNN.py` (see `chapter_variables` in `../compute.py`). Its result appears in the chapter as
`{{< var chNN.key >}}`. Return strings or nested dicts of strings. Numbers written to `_variables.yml` are summaries only, never a row. (Figures may plot points from the Sleep Study and Music & Mental Health files; speed dating and Healthyhorns are summaries only.)

- Converted chapters define `variables(data)`. `data` comes from `load_external()` in `../compute.py`: lists of dicts of
  strings from the public datasets in `external-data/` (`data["sleep"]`, `data["mxmh"]`, `data["dating"]`; blanks and ARFF `?`
  are ""), plus `data["sleep_columns"]` and `data["mxmh_columns"]` for working out Excel column letters. The site uses no class
  data. Chapter 04 is the model.
- Dataset citations, sizes and links are in `src.NAME.*` (see `SOURCES` in `../compute.py`).
- Chapter 04's worked-through `nm1` family (the "Why n - 1" story) stays in `compute.py`; it uses the sleep-study Drinks variable.
