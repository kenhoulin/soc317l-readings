"""Numbers for chapters/02-data-and-samples.qmd and its practice set (top-level key ch02).

variables(data) -> dict. Public data only (see load_external in ../compute.py), summaries only,
never a row. No class data.
  data["sleep"]  Sleep Study (college students): sample 1, LarkOwl and AllNighter.
  data["mxmh"]   Music & Mental Health survey (self-selected, online): sample 3.
  UT Healthyhorns Sleep brief (n = src.healthyhorns.n): sample 2, published percentages only.
Real-world constants carry their source here and in data/sources-02-data-and-samples.md.
Made-up teaching scenarios are computed and asserted here so the prose cannot drift.
"""


def _prop(x, n):
    return {"x": str(x), "n": str(n), "phat": f"{x / n:.2f}", "pct": f"{100 * x / n:.0f}"}


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# UT Healthyhorns Issues Brief: Sleep, fall 2023 (ACHA-NCHA III; web survey Oct 8-Nov 12, 2023;
# 2,478 respondents; "graduate student" includes graduate and professional students).
# The brief is one page (PDF page 1), "Met Sleep Recommendations", weeknights.
HH_N = 2478
HH_MET_UG, HH_MET_GRAD = "52.6", "57.8"

# UT Austin, fall 2026: https://www.utexas.edu/about/facts-and-figures (accessed 2026-12-17).
# The survey was fall 2023, so the comparison of sizes below is a rough guide only.
UT_UNDERGRADS = 44556
UT_TOTAL = 55172


def variables(data):
    sleep, mxmh = data["sleep"], data["mxmh"]
    columns = data["sleep_columns"]
    out = {}

    # Sample 1: the Sleep Study.
    n_all = len(sleep)
    last = n_all + 1  # header is row 1
    out["n"] = str(n_all)
    out["last_row"] = str(last)
    owl_col = col_letter(columns.index("LarkOwl"))
    night_col = col_letter(columns.index("AllNighter"))
    owl = [r["LarkOwl"] for r in sleep if r["LarkOwl"].strip() != ""]
    out["owl"] = _prop(sum(1 for v in owl if v == "Owl"), len(owl))
    night = [float(r["AllNighter"]) for r in sleep if r["AllNighter"].strip() != ""]
    out["night"] = _prop(sum(1 for v in night if v >= 1), len(night))
    out["owl_col"], out["night_col"] = owl_col, night_col

    # Sample 2: UT Healthyhorns. Compare its n with UT's enrollment (graduate and professional
    # students are in the survey, so the right total is all students, not undergraduates).
    out["ut"] = {
        "undergrads": f"{UT_UNDERGRADS:,}",
        "total": f"{UT_TOTAL:,}",
        "term": "fall 2026",
        "one_in": f"{round(UT_TOTAL / HH_N):,.0f}",
        "pct_of_total": f"{100 * HH_N / UT_TOTAL:.1f}",
    }
    out["hh"] = {"met_ug": HH_MET_UG, "met_grad": HH_MET_GRAD,
                 "gap": f"{float(HH_MET_GRAD) - float(HH_MET_UG):.1f}"}

    # Sample 3: the Music & Mental Health survey (self-selected online sample, any age).
    ages = [float(r["Age"]) for r in mxmh if r["Age"].strip() != ""]
    young = sum(1 for a in ages if 18 <= a <= 24)
    effects = [r["Music effects"] for r in mxmh if r["Music effects"].strip() != ""]
    improve = sum(1 for e in effects if e == "Improve")
    assert improve / len(effects) > 0.5, "the prose says most respondents say music improves their mental health"
    srt = sorted(ages)
    k = len(srt)
    out["mx"] = {
        "n": str(len(mxmh)),
        "n_age": str(len(ages)),
        "age_min": f"{min(ages):.0f}", "age_max": f"{max(ages):.0f}",
        "median_age": f"{(srt[(k - 1) // 2] + srt[k // 2]) / 2:.0f}",
        "young_pct": f"{100 * young / len(ages):.0f}",
        "improve": _prop(improve, len(effects)),
    }

    # Made-up tailgate poll in the story: 40 people asked, 34 say "a lot".
    tg = _prop(34, 40)
    assert tg["phat"] == "0.85" and tg["pct"] == "85"
    out["tailgate"] = tg

    # Excel formulas for section 5, on the Sleep Study file: LarkOwl in column owl_col and
    # AllNighter in column night_col, rows 2 to last. Quotes and > are written as entities so the
    # strings survive _variables.yml and sit inside <code> in a table.
    b = f"{owl_col}2:{owl_col}{last}"
    c = f"{night_col}2:{night_col}{last}"
    q = "&quot;"
    out["formula_html"] = {
        "count_yes": f"=COUNTIF({b},{q}Owl{q})",
        "count_all": f"=COUNTA({b})",
        "phat": f"=COUNTIF({b},{q}Owl{q})/COUNTA({b})",
        "night": f"=COUNTIF({c},{q}&gt;=1{q})/COUNTA({c})",
    }
    return out
