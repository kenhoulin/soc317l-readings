# Per-chapter numbers

One file per chapter: `chNN.py` (see `chapter_variables` in `../compute.py`). Its result appears in the chapter as
`{{< var chNN.key >}}`. Return strings or nested dicts of strings.

- Each file defines `variables(data)`. `data` comes from `load_external()` in `../compute.py`: lists of dicts of strings
  (blanks are ""). The Austin files are `data["food"]`, `["dogs"]`, `["pets"]`, `["hoods"]`, `["music"]`, `["trips"]`, `["days"]`, `["crash"]`
  and `["years"]`; `data[KEY + "_columns"]` gives the column order for Excel letters, and row i of the list is Excel row i + 2.
  `data["trips_pop"]` holds the true mean and SD of all bike trips. Side data: `data["mxmh"]`, `data["dating"]` (summaries only).
- Put an `assert` next to every number whose size, sign or significance the prose states in words.
- Test one chapter: `python tools/compute.py --only NN`.
- Chapter 04's `nm1` family (the "Why n - 1" story) stays in `compute.py`; it uses days in the shelter.
