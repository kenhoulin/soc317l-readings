"""Numbers for chapters/04-center-spread.qmd (key ch04). Public data only, summaries only.

variables(data) -> dict, where data comes from load_external() in ../compute.py:
  data["sleep"]  Sleep Study rows (Lock5 SleepStudy.csv, 253 college students)
  data["mxmh"]   Music & Mental Health survey rows (736 respondents)
No class data is used. Nothing here is a row; every value is a string.
Excel column letters are worked out from the real column order of each file, so the formulas
on the page name the columns students will actually see when they open the files.
(The figure for this chapter is made by ch04_shapes.py; its name does not match chNN.py,
so compute.py does not load it.)
"""
import math
import statistics as st

ALCOHOL_ORDER = ["Abstain", "Light", "Moderate", "Heavy"]
BPM_BAD = 1000  # no song, or heartbeat, runs this many beats per minute


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def plain(x):
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def commas(x, d=0):
    return f"{x:,.{d}f}"


def variables(data):
    sleep, mxmh = data["sleep"], data["mxmh"]
    out = {}

    # --- Drinks per week (sleep study): ratio, whole numbers, skewed right
    drinks = [float(r["Drinks"]) for r in sleep if r["Drinks"].strip() != ""]
    n = len(drinks)
    mean, med = st.mean(drinks), st.median(drinks)
    ss = sum((v - mean) ** 2 for v in drinks)
    var = ss / (n - 1)
    counts = {}
    for v in drinks:
        counts[v] = counts.get(v, 0) + 1
    top = max(counts.values())
    modes = sorted(v for v, c in counts.items() if c == top)
    # same rule as the claim in the prose: mean above median means a tail to the right
    assert mean > med, "Drinks: the prose says the mean is above the median"
    # the prose says: the mode is 0 (the students who do not drink), the mean is above the median
    assert modes == [0.0], "Drinks: the prose says the mode is 0"
    col = col_letter(data["sleep_columns"].index("Drinks"))
    rng = f"{col}2:{col}{n + 1}"
    out["drinks"] = {
        "n": str(n), "n_minus_1": str(n - 1), "sum": commas(sum(drinks)),
        "mean": f"{mean:.2f}", "median": plain(med), "ss": f"{ss:.2f}", "var": f"{var:.2f}",
        "sd": f"{math.sqrt(var):.2f}", "sd_pop": f"{st.pstdev(drinks):.2f}",
        "min": plain(min(drinks)), "max": plain(max(drinks)), "range": plain(max(drinks) - min(drinks)),
        "mode": " and ".join(plain(v) for v in modes), "mode_n": str(top), "n_modes": str(len(modes)),
        "n_above_mean": str(sum(1 for v in drinks if v > mean)),
        "n_zero": str(counts.get(0.0, 0)),
        "col": col, "range_cells": rng, "last_row": str(n + 1),
        "compare": "above" if mean - med > 0.005 else "below" if med - mean > 0.005 else "about the same as",
    }

    # --- LarkOwl: nominal, so the mode only
    lo = [r["LarkOwl"] for r in sleep if r["LarkOwl"].strip() != ""]
    lc = {c: lo.count(c) for c in sorted(set(lo))}
    ltop = max(lc, key=lambda c: lc[c])
    out["larkowl"] = {
        "n": str(len(lo)), "mode": ltop, "mode_n": str(lc[ltop]),
        "mode_pct": f"{100 * lc[ltop] / len(lo):.0f}", "n_categories": str(len(lc)),
        "owl_n": str(lc["Owl"]), "lark_n": str(lc["Lark"]),
    }

    # --- AlcoholUse: ordinal, so the median by position in the order, and the mode
    au = [r["AlcoholUse"] for r in sleep if r["AlcoholUse"].strip() != ""]
    srt = sorted(au, key=ALCOHOL_ORDER.index)
    k = len(srt)
    lo_c, hi_c = srt[(k - 1) // 2], srt[k // 2]
    ac = {c: au.count(c) for c in ALCOHOL_ORDER}
    atop = max(ALCOHOL_ORDER, key=lambda c: ac[c])
    out["alcohol"] = {
        "n": str(k),
        "median": lo_c if lo_c == hi_c else f"between {lo_c} and {hi_c}",
        "mode": atop, "mode_n": str(ac[atop]), "mode_pct": f"{100 * ac[atop] / k:.0f}",
        "abstain_n": str(ac["Abstain"]), "light_n": str(ac["Light"]),
        "mid": str(k // 2 + 1),  # position of the middle answer in the sorted list
    }

    assert ltop == "Neither" and atop == "Moderate" and lo_c == "Moderate", "prose names these"

    # --- BPM (Music & Mental Health survey): blanks and a data-entry error
    bcol = data["mxmh_columns"].index("BPM")
    letter = col_letter(bcol)
    rows_n = len(mxmh)
    bpm = [float(r["BPM"]) for r in mxmh if r["BPM"].strip() != ""]
    bad = [v for v in bpm if v >= BPM_BAD]
    clean = [v for v in bpm if v < BPM_BAD]
    assert len(bad) >= 1, "the prose uses an impossible BPM value"
    out["bpm"] = {
        "col": letter, "range_cells": f"{letter}2:{letter}{rows_n + 1}", "last_row": str(rows_n + 1),
        "rows": str(rows_n), "n": str(len(bpm)), "n_blank": str(rows_n - len(bpm)),
        "mean": commas(st.mean(bpm)), "median": plain(st.median(bpm)),
        "max": commas(max(bpm)), "n_bad": str(len(bad)),
        "mean_clean": f"{st.mean(clean):.1f}", "n_clean": str(len(clean)),
        "bad_limit": commas(BPM_BAD),
    }

    # --- Excel formulas, built from the real column positions. Ranges are relative (no $), so
    # nothing here can be misread as TeX math by pandoc.
    s, b = rng, out["bpm"]["range_cells"]
    out["formula"] = {
        "n": f"=COUNT({s})", "mean": f"=AVERAGE({s})", "median": f"=MEDIAN({s})",
        "mode": f"=MODE.SNGL({s})", "range": f"=MAX({s})-MIN({s})", "sd": f"=STDEV.S({s})",
        "var": f"=VAR.S({s})", "sd_pop": f"=STDEV.P({s})",
        "bpm_count": f"=COUNT({b})", "bpm_rows": f"=ROWS({b})", "bpm_blank": f"=COUNTBLANK({b})",
        "bpm_mean": f"=AVERAGE({b})", "bpm_median": f"=MEDIAN({b})", "bpm_max": f"=MAX({b})",
    }
    return out
