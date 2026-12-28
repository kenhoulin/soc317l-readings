"""Numbers for chapters/03-variables-measurement.qmd and its practice set (top-level key ch03).

variables(data) receives the public datasets from load_external() in ../compute.py:
  data["music"]  2022 Austin Music Census rows (people who work in Austin music; volunteers)
  data["mxmh"]   Music & Mental Health survey rows (736 respondents, self-selected, any age)
and returns SUMMARIES ONLY: counts of variables per level, category counts and percents, medians,
means of codes. Never a row. No class data is used. The made-up teaching lists (the mini Excel sheet,
the temperature arithmetic) are computed here too, so the page cannot drift from the arithmetic.
"""
import statistics as st
from pathlib import Path

IMAGES = Path(__file__).resolve().parent.parent.parent / "images"

# The variables that section 4 of the chapter sorts, with their level of measurement.
# (dataset, column, level). variables() checks that every column exists in its file.
SORTED_VARS = [
    ("music", "Housing", "nominal"), ("music", "RentStruggle", "nominal"),
    ("mxmh", "Fav genre", "nominal"), ("mxmh", "Primary streaming service", "nominal"),
    ("music", "StayInAustin", "ordinal"), ("music", "YearsExperience", "ordinal"),
    ("music", "AgeGroup", "ordinal"),
    ("mxmh", "Anxiety", "ordinal"), ("mxmh", "Frequency [Rock]", "ordinal"),
    ("music", "DistanceMiles", "ratio"), ("mxmh", "Hours per day", "ratio"),
    ("mxmh", "BPM", "ratio"),
]

# Answer choices in their natural order.
HOUSING = ["Homeowner", "Renter", "Other"]
STAY = ["Definitely No", "Maybe No", "Unsure", "Maybe Yes", "Definitely Yes"]
AGE = ["18 to 24", "25 to 39", "40 to 54", "55 to 64", "65 or more"]
STREAM = ["Spotify", "YouTube Music", "Apple Music", "Pandora", "Other streaming service",
          "I do not use a streaming service."]           # the order used for "code in listed order"


def plain(x, d=2):
    """Integers without a decimal point, otherwise d decimals."""
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.{d}f}"


def bare(x, d=2):
    """Like plain, but an exact value is not padded (2.4, not 2.40)."""
    s = plain(x, d)
    return s.rstrip("0").rstrip(".") if "." in s else s


def pct(k, n):
    return f"{100 * k / n:.0f}"


def answered(rows, col):
    return [r[col].strip() for r in rows if r[col].strip() != ""]


def ordinal_median(values, order):
    """Median category of an ordered variable: the middle answer after sorting by the order."""
    pos = {c: i for i, c in enumerate(order)}
    srt = sorted(values, key=lambda c: pos[c])
    k = len(srt)
    lo, hi = srt[(k - 1) // 2], srt[k // 2]
    return lo if lo == hi else f"between {lo} and {hi}"



def levels_summary(data):
    for ds, col, _lv in SORTED_VARS:
        assert col in data[ds][0], ("ch03.py: column missing from the data", ds, col)
    count = {lv: sum(1 for _d, _c, l in SORTED_VARS if l == lv) for lv in ("nominal", "ordinal", "interval", "ratio")}
    assert sum(count.values()) == len(SORTED_VARS)
    assert count["interval"] == 0, "prose: none of the sorted variables is interval"
    return {
        "n_sorted": str(len(SORTED_VARS)),
        "n_nominal": str(count["nominal"]), "n_ordinal": str(count["ordinal"]),
        "n_interval": str(count["interval"]), "n_ratio": str(count["ratio"]),
        "n_people": f'{len(data["music"]):,}', "n_cols": str(len(data["music_columns"])),
        "n_mxmh": str(len(data["mxmh"])), "n_mxmh_cols": str(len(data["mxmh_columns"])),
    }


def housing(rows):
    vals = answered(rows, "Housing")
    assert set(vals) == set(HOUSING), set(vals)
    n = len(vals)
    c = {k: vals.count(k) for k in HOUSING}
    top = max(HOUSING, key=lambda k: c[k])
    assert top == "Homeowner" and c[top] < n / 2, "prose: Homeowner is the mode but not a majority"
    out = {"n": f"{n:,}", "n_blank": str(len(rows) - n), "mode": top, "mode_n": str(c[top]),
           "mode_pct": pct(c[top], n)}
    for k in HOUSING:
        out[k.lower()] = str(c[k])
        out[k.lower() + "_pct"] = pct(c[k], n)
    return out


def stream_codes(rows):
    """The same answers coded two ways: the 'mean' changes although nobody moved."""
    vals = answered(rows, "Primary streaming service")
    assert set(vals) <= set(STREAM), set(vals) - set(STREAM)
    order_a = STREAM                  # the order the answers are listed in the chapter
    order_b = sorted(STREAM)          # alphabetical
    assert order_a != order_b
    code_a = {a: i for i, a in enumerate(order_a, start=1)}
    code_b = {a: i for i, a in enumerate(order_b, start=1)}
    mean_a = st.mean(code_a[v] for v in vals)
    mean_b = st.mean(code_b[v] for v in vals)
    counts = {a: vals.count(a) for a in STREAM}
    mode = max(STREAM, key=lambda a: counts[a])
    out = {
        "n": str(len(vals)),
        "mean_a": f"{mean_a:.2f}", "mean_b": f"{mean_b:.2f}",
        "same": "yes" if f"{mean_a:.2f}" == f"{mean_b:.2f}" else "no",
        "mode": mode, "mode_n": str(counts[mode]), "mode_pct": pct(counts[mode], len(vals)),
        "mode_code_a": str(code_a[mode]), "mode_code_b": str(code_b[mode]),
        "n_categories": str(len(STREAM)),
    }
    for i, a in enumerate(order_a, start=1):
        out[f"a{i}"] = a
        out[f"a{i}_code_b"] = str(code_b[a])
    assert out["same"] == "no", "the prose says the two codings give different means"
    return out


def age_groups(rows):
    vals = answered(rows, "AgeGroup")
    assert set(vals) == set(AGE), set(vals)
    n = len(vals)
    c = [vals.count(a) for a in AGE]
    top = max(range(len(AGE)), key=lambda i: c[i])
    assert n % 2 == 0, "prose: two middle positions, with the same number of people on each side"
    out = {"n": f"{n:,}", "median": ordinal_median(vals, AGE),
           "mode": AGE[top], "mode_n": str(c[top]),
           "mid_pos": f"positions {n // 2:,} and {n // 2 + 1:,}", "mid_before": f"{n // 2 - 1:,}"}
    run = 0
    for i, k in enumerate(c, start=1):
        run += k
        out[f"c{i}"] = str(k)
        out[f"cum{i}"] = f"{run:,}"
    assert out["median"] == "40 to 54" and out["mode"] == "25 to 39", "prose: median and mode differ"
    return out


def anxiety(rows):
    """Anxiety: a 0 to 10 self-rating (Music & Mental Health survey). Ordinal, or interval by judgment call."""
    vals = [float(v) for v in answered(rows, "Anxiety")]
    assert min(vals) >= 0 and max(vals) <= 10
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    top = max(counts.values())
    modes = sorted(k for k, c in counts.items() if c == top)
    return {
        "n": str(len(vals)), "median": plain(st.median(vals), 1),
        "mode": " and ".join(plain(m, 1) for m in modes), "mode_n": str(top),
        "mean": f"{st.mean(vals):.2f}",
    }


def distance_ladder(rows):
    """One ratio variable taken down the ladder: exact miles, then bins, then yes/no."""
    vals = [float(v) for v in answered(rows, "DistanceMiles")]
    n = len(vals)
    assert all(v == int(v) and v >= 0 for v in vals), "prose: the file records whole miles"
    b = [sum(1 for v in vals if v < 5), sum(1 for v in vals if 5 <= v <= 9),
         sum(1 for v in vals if 10 <= v <= 19), sum(1 for v in vals if v >= 20)]
    assert sum(b) == n
    order = ["0 to 4", "5 to 9", "10 to 19", "20 or more"]
    binned = []
    for label, k in zip(order, b):
        binned += [label] * k
    yes = sum(1 for v in vals if v >= 10)          # "10 miles or more": the same cut as the bins
    assert yes == b[2] + b[3], "prose: the yes/no row can be worked out from the binned row"
    return {
        "n": f"{n:,}", "mean": f"{st.mean(vals):.2f}", "median": plain(st.median(vals), 1),
        "bin0": str(b[0]), "bin1": str(b[1]), "bin2": str(b[2]), "bin3": str(b[3]),
        "bin_median": ordinal_median(binned, order),
        "yes": str(yes), "no": f"{n - yes:,}", "yes_pct": pct(yes, n),
    }


def temperature():
    """Why 'twice as hot' fails on an interval scale. Conversion formulas: NIST (see sources file)."""
    def f_to_c(f):
        return (f - 32) / 1.8

    lo_f, hi_f = 50, 100
    lo_c, hi_c = f_to_c(lo_f), f_to_c(hi_f)
    lo_k, hi_k = lo_c + 273.15, hi_c + 273.15
    assert abs(lo_c - 10) < 1e-9 and abs(hi_c - 37.7777777) < 1e-6
    # differences survive a change of unit: two gaps that are equal in F are equal in C
    a, b, c, d = 50, 70, 80, 100
    gap1_c, gap2_c = f_to_c(b) - f_to_c(a), f_to_c(d) - f_to_c(c)
    assert abs(gap1_c - gap2_c) < 1e-9
    return {
        "lo_f": str(lo_f), "hi_f": str(hi_f),
        "lo_c": plain(lo_c), "hi_c": f"{hi_c:.1f}",
        "ratio_f": plain(hi_f / lo_f), "ratio_c": f"{hi_c / lo_c:.1f}",
        "lo_k": f"{lo_k:.2f}", "hi_k": f"{hi_k:.2f}", "ratio_k": f"{hi_k / lo_k:.2f}",
        "more_pct_k": f"{100 * (hi_k / lo_k - 1):.0f}", "more_pct_f": f"{100 * (hi_f / lo_f - 1):.0f}",
        "gap_f": str(b - a), "gap_c": f"{gap1_c:.1f}",
        "g1": str(a), "g2": str(b), "g3": str(c), "g4": str(d),
        "zero_c_in_f": plain(0 * 1.8 + 32), "zero_c_in_k": "273.15",
    }



# The small eight-row sheet of section 5: written for the chapter, not rows of any file. ONE definition: the table in the
# chapter, the formula results below, and the workbook datasets/chapter-3-practice.xlsx (tools/prepare_austin.py) all use it.
MINI_SHEET = {
    "Housing": ["Renter", "Homeowner", "Renter", "Other", "Renter", "Homeowner", "Renter", "Other"],
    "StayInAustin": ["Definitely Yes", "Maybe Yes", "Unsure", "Definitely Yes", "Maybe No", "Maybe Yes", "Definitely Yes", "Unsure"],
    "Anxiety": [7, 8, 2, 7, 5, 1, 7, 5],
    "DistanceMiles": [3, 0, 8, 25, 5, 12, 10, 1],
}


def mini_sheet():
    """The small eight-row sheet of section 5 and the result of every formula shown there."""
    house, plan, anx, miles = (MINI_SHEET[k] for k in ("Housing", "StayInAustin", "Anxiety", "DistanceMiles"))
    n = len(house)
    assert len(plan) == len(anx) == len(miles) == n == 8
    out = {"n": str(n), "first_row": "2", "last_row": str(n + 1)}
    for i in range(n):
        out[f"r{i + 2}"] = {"house": house[i], "plan": plan[i], "anx": str(anx[i]), "miles": str(miles[i])}
    renter = house.count("Renter")
    out["renter"] = str(renter)
    out["renter_share"] = bare(renter / n)
    out["renter_pct"] = pct(renter, n)
    out["owner"] = str(house.count("Homeowner"))
    out["other"] = str(house.count("Other"))
    assert renter + house.count("Homeowner") + house.count("Other") == n
    out["defyes"] = str(plan.count("Definitely Yes"))
    out["anx7"] = str(anx.count(7))
    out["miles10plus"] = str(sum(1 for v in miles if v >= 10))
    out["anx_mean"] = plain(st.mean(anx))
    out["miles_mean"] = plain(st.mean(miles))
    assert (renter, out["owner"], out["defyes"], out["anx7"], out["miles10plus"]) == (4, "2", "3", "3", "3")
    assert out["anx_mean"] == "5.25" and out["miles_mean"] == "8"
    return out


def census_column(rows, columns):
    """Where HealthInsurance sits in the downloaded file, for the Excel section."""
    col = col_letter(columns.index("HealthInsurance"))
    last = len(rows) + 1
    return {"col": col, "last_row": str(last), "formula": f'=COUNTIF({col}2:{col}{last},&quot;Yes&quot;)',
            "yes": f'{answered(rows, "HealthInsurance").count("Yes"):,}',
            "no": f'{answered(rows, "HealthInsurance").count("No"):,}', "blank": f'{len(rows) - len(answered(rows, "HealthInsurance")):,}',
            "f_no": f'=COUNTIF({col}2:{col}{last},&quot;No&quot;)', "f_blank": f'=COUNTBLANK({col}2:{col}{last})',
            "stay_col": col_letter(columns.index("StayInAustin"))}


def small_checks():
    """Arithmetic used in the quiz, Spot the mistake and the practice set (all made-up lists)."""
    # Section 3: coding four answers 1, 2, 3, 4 or 1, 2, 3, 10 keeps the order but moves the mean.
    answers = [2, 3, 3, 4, 5, 5, 5]          # seven StayInAustin-style answers as codes 1 to 5
    stretched = [{5: 10}.get(v, v) for v in answers]
    assert st.median(answers) == 4 and st.median(stretched) == 4
    out = {
        "ord_mean_a": bare(st.mean(answers)), "ord_mean_b": bare(st.mean(stretched)),
        "ord_sum_a": str(sum(answers)), "ord_sum_b": str(sum(stretched)),
        "ord_median": STAY[4 - 1],           # code 4 = Maybe Yes
    }
    # Spot the mistake: five made-up answers to "which app", coded 1 = TikTok, 2 = Instagram,
    # 3 = YouTube, 4 = Snapchat: codes 1, 1, 2, 4, 4.
    out["app_mean"] = bare(st.mean([1, 1, 2, 4, 4]))
    # Check yourself / practice: jersey numbers 3, 7, 11 and a ten-answer travel list.
    out["jersey_mean"] = plain(st.mean([3, 7, 11]))
    travel = ["Walk"] * 5 + ["Bus"] * 3 + ["Bike or scooter"] * 1 + ["Car"] * 1
    out["travel_n"] = str(len(travel))
    out["travel_walk_pct"] = pct(travel.count("Walk"), len(travel))
    # Practice: nights out 0, 1, 2, 2, 3, 4 turned into bins "None", "1 or 2", "3 or more".
    nights = [0, 1, 2, 2, 3, 4]
    out["nights_mean"] = plain(st.mean(nights))
    out["nights_bins"] = "{}, {}, {}".format(sum(1 for v in nights if v == 0),
                                             sum(1 for v in nights if 1 <= v <= 2),
                                             sum(1 for v in nights if v >= 3))
    assert out["app_mean"] == "2.4" and out["jersey_mean"] == "7" and out["travel_walk_pct"] == "50"
    assert out["nights_mean"] == "2" and out["nights_bins"] == "1, 3, 2"
    assert out["ord_median"] == "Maybe Yes"
    return out



# ---------------------------------------------------------------- figure: the three columns
INK, MUTED, GRID, BAR, ACCENT = "#1f2933", "#4a5560", "#d5dbe1", "#1f6f8b", "#8a3d00"
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif\""
MONO = "Consolas, 'Courier New', monospace"


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _t(x, y, s, size=13, anchor="middle", weight=400, fill=INK, family=None, rotate=None):
    fam = f' font-family="{family}"' if family else ""
    rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}"{fam}{rot}>{_esc(s)}</text>')


def _l(x1, y1, x2, y2, stroke=INK, w=1.5, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}"{d}{extra}/>'


def _r(x, y, w, h, fill=BAR, stroke=None):
    s = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{max(h, 0):.1f}" fill="{fill}"{s}/>'


def col_letter(i):
    """0 -> A, 25 -> Z, 26 -> AA."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# Section 1's sketch of the music census file: the real column names and letters, illustrative
# answers (not rows of the file). Row 4 is the person in the story.
SHEET_COLS = ["Role", "YearsExperience", "Housing", None, "StayInAustin", None, "DistanceMiles", None]  # None = hidden
SHEET_ROWS = [
    ["Creative", "More than 10", "Homeowner", "Unsure", 12],
    ["Industry", "3 to 5", "Other", "Definitely Yes", 3],
    ["Creative", "6 to 10", "Renter", "Maybe Yes", 8],
    ["Venue", "Less than 3", "Renter", "Maybe No", 2],
    ["Creative", "More than 10", "Homeowner", "Definitely Yes", 25],
    ["Industry", "6 to 10", "Renter", "Unsure", 5],
]
STORY_ROW = 2                       # index in SHEET_ROWS; spreadsheet row 4
KIND = {"Housing": "a name", "StayInAustin": "a rank", "DistanceMiles": "an amount"}


def fig_sheet(rows, columns):
    for r in SHEET_ROWS:
        assert r[2] in HOUSING and r[3] in STAY and r[0] in {x["Role"] for x in rows}
        assert r[1] in {x["YearsExperience"] for x in rows}
    assert SHEET_ROWS[STORY_ROW][2:4] == ["Renter", "Maybe Yes"]          # the story's cells
    named = [c for c in SHEET_COLS if c]
    idx = {c: columns.index(c) for c in named}
    widths = {"Role": 80, "YearsExperience": 134, "Housing": 100, "StayInAustin": 122, "DistanceMiles": 120, None: 44}
    X0, RN, Y0, HL, RH = 14, 46, 14, 26, 30          # left, row-number width, top, letter-row and row heights
    xs, x = [], X0 + RN
    for c in SHEET_COLS:
        xs.append(x)
        x += widths[c]
    W = x + 14
    n_data = len(SHEET_ROWS)
    y_head = Y0 + HL
    y_dots = y_head + RH * (n_data + 1)
    y_end = y_dots + 26
    H = y_end + 78
    HEAD, LINE, HI_FILL = "#eef1f4", "#c3cbd2", "#fbeee4"
    b = [_r(X0, Y0, x - X0, y_end - Y0, "#ffffff", LINE),
         _r(X0, Y0, x - X0, HL, HEAD), _r(X0, Y0, RN, y_end - Y0, HEAD)]
    # column letters, with hidden ranges shown as a gap
    hidden = []
    prev = -1
    for c, cx in zip(SHEET_COLS, xs):
        w = widths[c]
        if c:
            b.append(_t(cx + w / 2, Y0 + 18, col_letter(idx[c]), 13, fill=MUTED))
            prev = idx[c]
        else:
            nxt = next((idx[k] for k in SHEET_COLS[SHEET_COLS.index(c, xs.index(cx)) + 1:] if k), len(columns))
            hidden.append((col_letter(prev + 1), col_letter(nxt - 1)))
            b.append(_r(cx, Y0, w, y_end - Y0, "#f6f7f9"))
            b.append(_t(cx + w / 2, (y_head + y_dots) / 2, "…", 18, fill=MUTED))
        b.append(_l(cx, Y0, cx, y_end, LINE, 1))
    b.append(_l(x, Y0, x, y_end, LINE, 1))
    # row numbers and horizontal lines
    for i in range(n_data + 1):
        y = y_head + RH * i
        b.append(_t(X0 + RN / 2, y + 20, i + 1, 13, fill=MUTED))
        b.append(_l(X0, y, x, y, LINE, 1))
    b.append(_l(X0, y_dots, x, y_dots, LINE, 1))
    b.append(_r(xs[0] + 1, y_dots + 1, x - xs[0] - 2, y_end - y_dots - 2, "#ffffff"))   # one merged cell
    b.append(_t(X0 + RN / 2, y_dots + 19, "⋮", 15, fill=MUTED))
    b.append(_t(xs[0] + 8, y_dots + 18, f"… down to row {len(rows) + 1}: one row per person, {len(rows):,} in all",
                12, "start", fill=MUTED))
    # story row highlight (the three columns of the story)
    ys = y_head + RH * (STORY_ROW + 1)
    for c, cx in zip(SHEET_COLS, xs):
        if c in KIND:
            b.append(_r(cx + 1, ys + 1, widths[c] - 2, RH - 2, HI_FILL))
    # header row and cells: text left-aligned, numbers right-aligned, as Excel does
    data_cols = [c for c in SHEET_COLS if c]
    for c, cx in zip(SHEET_COLS, xs):
        if not c:
            continue
        w = widths[c]
        b.append(_t(cx + 7, y_head + 20, c, 13.5, "start", 700, INK, MONO))
        j = data_cols.index(c)
        for i, r in enumerate(SHEET_ROWS):
            v, y = r[j], y_head + RH * (i + 1) + 20
            if isinstance(v, int):
                b.append(_t(cx + w - 8, y, v, 14, "end"))
            else:
                b.append(_t(cx + 7, y, v, 14, "start"))
    for c, cx in zip(SHEET_COLS, xs):
        if c in KIND:
            b.append(f'<rect x="{cx + 1:.1f}" y="{ys + 1:.1f}" width="{widths[c] - 2:.1f}" height="{RH - 2:.1f}" '
                     f'fill="none" stroke="{ACCENT}" stroke-width="2.5"/>')
            mid = cx + widths[c] / 2
            b.append(_l(cx + 6, y_end + 12, cx + widths[c] - 6, y_end + 12, ACCENT, 2))
            b.append(_l(mid, y_end + 12, mid, y_end + 20, ACCENT, 2))
            b.append(_t(mid, y_end + 40, KIND[c], 15, weight=700, fill=ACCENT))
    parts = [a if a == z else f"{a} to {z}" for a, z in hidden]
    hid = ", ".join(parts[:-1]) + ", and " + parts[-1]
    title = (f"Sketch of the music census sheet: {len(columns)} columns, {len(rows):,} rows, one per person. "
             f"Columns {hid} are hidden. Row 4, highlighted: Housing Renter (a name), "
             f"StayInAustin Maybe Yes (a rank), DistanceMiles {SHEET_ROWS[STORY_ROW][4]} (an amount).")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" role="img" {FONT}>\n'
           f'<title>{_esc(title)}</title>\n<rect width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>\n'
           + "\n".join(b) + "\n</svg>\n")
    info = {"hidden": hid, "story_miles": str(SHEET_ROWS[STORY_ROW][4]),
            "rows": str(len(SHEET_ROWS)), "last_row": str(len(rows) + 1)}
    return svg, info


def fig_coding(chk):
    """Same seven answers coded two ways: the mean moves, the middle answer does not."""
    answers = [2, 3, 3, 4, 5, 5, 5]
    stretch = {1: 1, 2: 2, 3: 3, 4: 4, 5: 10}
    X0, X1, PH = 50, 630, 188
    sx = lambda v: X0 + (X1 - X0) * v / 10
    panels = [("Definitely Yes coded as 5", {k: k for k in stretch}, "end"),
              ("Definitely Yes coded as 10", stretch, "start")]
    b, means = [], []
    for i, (title, code, anchor) in enumerate(panels):
        y0 = i * PH
        ya = y0 + 120
        vals = [code[a] for a in answers]
        mean, med = st.mean(vals), st.median(vals)
        means.append(bare(mean))
        assert med == 4 and STAY[int(med) - 1] == chk["ord_median"]
        if i:
            b.append(_l(14, y0, 666, y0, GRID, 1))
        b.append(_t(X0, y0 + 22, title, 15, "start", 700))
        b.append(_l(X0 - 10, ya, X1 + 10, ya, MUTED, 1.5))
        for t in range(11):
            b.append(_l(sx(t), ya, sx(t), ya + 5, MUTED, 1.5))
            b.append(_t(sx(t), ya + 20, t, 12, fill=MUTED))
        for a in range(1, 6):
            # every other label drops a line so neighbors do not collide
            b.append(_t(sx(code[a]), ya + (36 if a % 2 else 52), STAY[a - 1], 12,
                        fill=ACCENT if a == 5 else INK, weight=700 if a == 5 else 400))
        seen = {}
        for a in answers:
            k = seen.get(a, 0)
            seen[a] = k + 1
            col = ACCENT if a == 5 else BAR
            b.append(f'<circle cx="{sx(code[a]):.1f}" cy="{ya - 11 - 17 * k:.1f}" r="8" fill="{col}"/>')
        ytop = ya - 64
        b.append(_l(sx(med), ytop, sx(med), ya, INK, 2))
        # bottom panel: the mean moves right, so the middle label goes left of its line
        b.append(_t(sx(med) + (-6 if i else 6), ytop - 6, f"middle: {chk['ord_median']}", 13, "end" if i else "start", 700))
        b.append(f'<line x1="{sx(mean):.1f}" y1="{ytop}" x2="{sx(mean):.1f}" y2="{ya}" stroke="{ACCENT}" '
                 f'stroke-width="2.5" stroke-dasharray="6 4"/>')
        dx = -6 if anchor == "end" else 6
        b.append(_t(sx(mean) + dx, ytop - 6, f"mean {bare(mean)}", 13, anchor, 700, ACCENT))
    assert means == [chk["ord_mean_a"], chk["ord_mean_b"]]
    W, H = 680, PH * 2
    title = (f"Two number lines with the same seven answers. Definitely Yes coded as 5: mean {means[0]}, middle answer "
             f"Maybe Yes. Definitely Yes coded as 10: mean {means[1]}, middle answer still Maybe Yes.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" {FONT}>\n'
            f'<title>{_esc(title)}</title>\n<rect width="{W}" height="{H}" fill="#ffffff"/>\n'
            + "\n".join(b) + "\n</svg>\n")


def write_figures(figs):
    IMAGES.mkdir(exist_ok=True)
    for name, svg in figs.items():
        path = IMAGES / name
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8", newline="\n")


def variables(data):
    music, mxmh = data["music"], data["mxmh"]
    house, miles = housing(music), distance_ladder(music)
    sheet_svg, sheet_info = fig_sheet(music, data["music_columns"])
    chk = small_checks()
    write_figures({"03-sheet.svg": sheet_svg, "03-coding.svg": fig_coding(chk)})
    return {
        "survey": levels_summary(data),
        "house": house,
        "age": age_groups(music),
        "stream": stream_codes(mxmh),
        "anx": anxiety(mxmh),
        "miles": miles,
        "temp": temperature(),
        "sheet": mini_sheet(),
        "file": census_column(music, data["music_columns"]),
        # Section 5 (How to do it in Excel) uses music-census-18to24.xlsx, every respondent aged 18 to 24.
        "sm": census_column(data["music_s"], data["music_s_columns"]),
        "chk": chk,
        "fig": sheet_info,
    }
