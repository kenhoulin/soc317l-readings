"""Numbers for chapters/03-variables-measurement.qmd and its practice set (top-level key ch03).

variables(data) receives the public datasets from load_external() in ../compute.py:
  data["sleep"]  Sleep Study rows (Lock5 SleepStudy.csv, 253 college students)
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
    ("sleep", "LarkOwl", "nominal"), ("sleep", "Gender", "nominal"),
    ("mxmh", "Fav genre", "nominal"), ("mxmh", "Primary streaming service", "nominal"),
    ("sleep", "AlcoholUse", "ordinal"), ("sleep", "ClassYear", "ordinal"),
    ("mxmh", "Anxiety", "ordinal"), ("mxmh", "Frequency [Rock]", "ordinal"),
    ("sleep", "Drinks", "ratio"), ("sleep", "AverageSleep", "ratio"),
    ("sleep", "ClassesMissed", "ratio"), ("mxmh", "Hours per day", "ratio"),
]

# Answer choices in their natural order.
LARKOWL = ["Lark", "Neither", "Owl"]                     # as in the file's own wording, alphabetical
ALCOHOL = ["Abstain", "Light", "Moderate", "Heavy"]
STREAM = ["Spotify", "YouTube Music", "Apple Music", "Pandora", "Other streaming service",
          "I do not use a streaming service."]           # the order used for "code in listed order"


def plain(x, d=2):
    """Integers without a decimal point, otherwise d decimals."""
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.{d}f}"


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
    return {
        "n_sorted": str(len(SORTED_VARS)),
        "n_nominal": str(count["nominal"]), "n_ordinal": str(count["ordinal"]),
        "n_interval": str(count["interval"]), "n_ratio": str(count["ratio"]),
        "n_students": str(len(data["sleep"])), "n_cols": str(len(data["sleep_columns"])),
        "n_mxmh": str(len(data["mxmh"])), "n_mxmh_cols": str(len(data["mxmh_columns"])),
    }


def larkowl(rows):
    vals = answered(rows, "LarkOwl")
    assert set(vals) == set(LARKOWL), set(vals)
    n = len(vals)
    c = {k: vals.count(k) for k in LARKOWL}
    top = max(LARKOWL, key=lambda k: c[k])
    out = {"n": str(n), "mode": top, "mode_n": str(c[top]), "mode_pct": pct(c[top], n)}
    for k in LARKOWL:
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


def alcohol(rows):
    vals = answered(rows, "AlcoholUse")
    assert set(vals) <= set(ALCOHOL)
    n = len(vals)
    c = [vals.count(a) for a in ALCOHOL]
    top = max(range(len(ALCOHOL)), key=lambda i: c[i])
    out = {"n": str(n), "median": ordinal_median(vals, ALCOHOL),
           "mode": ALCOHOL[top], "mode_n": str(c[top]),
           "mid_pos": f"position {(n + 1) // 2}" if n % 2 else f"positions {n // 2} and {n // 2 + 1}"}
    run = 0
    for i, k in enumerate(c, start=1):
        run += k
        out[f"c{i}"] = str(k)
        out[f"cum{i}"] = str(run)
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


def drinks_ladder(rows):
    """One ratio variable taken down the ladder: exact counts, then bins, then yes/no."""
    vals = [float(v) for v in answered(rows, "Drinks")]
    n = len(vals)
    assert all(v == int(v) for v in vals)
    b = [sum(1 for v in vals if v == 0), sum(1 for v in vals if 1 <= v <= 5),
         sum(1 for v in vals if 6 <= v <= 10), sum(1 for v in vals if v >= 11)]
    assert sum(b) == n
    order = ["None", "1 to 5", "6 to 10", "11 or more"]
    binned = []
    for label, k in zip(order, b):
        binned += [label] * k
    yes = n - b[0]
    return {
        "n": str(n), "mean": f"{st.mean(vals):.2f}", "median": plain(st.median(vals), 1),
        "bin0": str(b[0]), "bin1": str(b[1]), "bin2": str(b[2]), "bin3": str(b[3]),
        "bin_median": ordinal_median(binned, order),
        "yes": str(yes), "no": str(b[0]), "yes_pct": pct(yes, n),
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



def mini_sheet():
    """The made-up eight-row sheet of section 5 and the result of every formula shown there."""
    lark = ["Neither", "Owl", "Neither", "Lark", "Neither", "Owl", "Neither", "Lark"]
    alc = ["Heavy", "Moderate", "Light", "Heavy", "Abstain", "Moderate", "Heavy", "Light"]
    anx = [7, 8, 2, 7, 5, 1, 7, 5]
    drinks = [3, 0, 1, 12, 0, 2, 5, 1]
    n = len(lark)
    assert len(alc) == len(anx) == len(drinks) == n == 8
    out = {"n": str(n), "first_row": "2", "last_row": str(n + 1)}
    for i in range(n):
        out[f"r{i + 2}"] = {"lark": lark[i], "alc": alc[i], "anx": str(anx[i]), "drinks": str(drinks[i])}
    nei = lark.count("Neither")
    out["nei"] = str(nei)
    out["nei_share"] = plain(nei / n)
    out["nei_pct"] = pct(nei, n)
    out["owl"] = str(lark.count("Owl"))
    out["lark"] = str(lark.count("Lark"))
    assert nei + lark.count("Owl") + lark.count("Lark") == n
    out["heavy"] = str(alc.count("Heavy"))
    out["anx7"] = str(anx.count(7))
    out["drinks0"] = str(drinks.count(0))
    out["drinks3plus"] = str(sum(1 for v in drinks if v >= 3))
    out["anx_mean"] = plain(st.mean(anx))
    out["anx_median"] = plain(st.median(anx), 1)
    out["drinks_mean"] = plain(st.mean(drinks))
    assert (nei, out["owl"], out["heavy"], out["anx7"], out["drinks0"], out["drinks3plus"]) == (4, "2", "3", "3", "2", "3")
    assert out["anx_mean"] == "5.25" and out["drinks_mean"] == "3" and out["anx_median"] == "6"
    return out


def small_checks():
    """Arithmetic used in the quiz, Spot the mistake and the practice set (all made-up lists)."""
    # Section 3: coding four answers 1, 2, 3, 4 or 1, 2, 3, 10 keeps the order but moves the mean.
    answers = [1, 2, 2, 3, 4, 4, 4]          # seven made-up AlcoholUse answers as codes 1 to 4
    stretched = [{1: 1, 2: 2, 3: 3, 4: 10}[v] for v in answers]
    assert st.median(answers) == 3 and st.median(stretched) == 3
    out = {
        "ord_mean_a": f"{st.mean(answers):.2f}", "ord_mean_b": f"{st.mean(stretched):.2f}",
        "ord_median": ALCOHOL[3 - 1],        # code 3 = Moderate
    }
    # Spot the mistake: five made-up answers to "which app", coded 1 = TikTok, 2 = Instagram,
    # 3 = YouTube, 4 = Snapchat: codes 1, 1, 2, 4, 4.
    out["app_mean"] = plain(st.mean([1, 1, 2, 4, 4]))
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
    assert out["app_mean"] == "2.40" and out["jersey_mean"] == "7" and out["travel_walk_pct"] == "50"
    assert out["nights_mean"] == "2" and out["nights_bins"] == "1, 3, 2"
    assert out["ord_median"] == "Moderate"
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


# Section 1's sketch of the Sleep Study file: the real column names and letters, illustrative
# answers. Not rows of the file (the site never shows a row). Row 4 is the student in the story.
SHEET_COLS = ["Gender", "ClassYear", "LarkOwl", None, "AlcoholUse", "Drinks", None]   # None = hidden columns
SHEET_ROWS = [
    [0, 2, "Neither", "Light", 3],
    [1, 1, "Owl", "Moderate", 8],
    [0, 3, "Neither", "Moderate", 6],
    [0, 2, "Lark", "Abstain", 0],
    [1, 4, "Neither", "Heavy", 15],
    [0, 1, "Owl", "Light", 2],
]
STORY_ROW = 2                       # index in SHEET_ROWS; spreadsheet row 4
KIND = {"LarkOwl": "a name", "AlcoholUse": "a rank", "Drinks": "an amount"}


def fig_sheet(rows, columns):
    for r in SHEET_ROWS:
        assert r[2] in LARKOWL and r[3] in ALCOHOL and str(r[0]) in {x["Gender"] for x in rows}
        assert str(r[1]) in {x["ClassYear"] for x in rows}
    assert SHEET_ROWS[STORY_ROW][2:4] == ["Neither", "Moderate"]          # the story's cells
    named = [c for c in SHEET_COLS if c]
    idx = {c: columns.index(c) for c in named}
    widths = {"Gender": 84, "ClassYear": 96, "LarkOwl": 104, "AlcoholUse": 118, "Drinks": 84, None: 44}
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
    b.append(_t(xs[0] + 8, y_dots + 18, f"… down to row {len(rows) + 1}: one row per student, {len(rows)} in all",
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
    hid = " and ".join(f"{a} to {z}" for a, z in hidden)
    title = (f"Sketch of the Sleep Study sheet: {len(columns)} columns, {len(rows)} student rows. "
             f"Columns {hid} are hidden. Row 4, highlighted: LarkOwl Neither (a name), "
             f"AlcoholUse Moderate (a rank), Drinks {SHEET_ROWS[STORY_ROW][4]} (an amount).")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" role="img" {FONT}>\n'
           f'<title>{_esc(title)}</title>\n<rect width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>\n'
           + "\n".join(b) + "\n</svg>\n")
    info = {"hidden": hid, "story_drinks": str(SHEET_ROWS[STORY_ROW][4]),
            "rows": str(len(SHEET_ROWS)), "last_row": str(len(rows) + 1)}
    return svg, info


def fig_coding(chk):
    """Same seven answers coded two ways: the mean moves, the middle answer does not."""
    answers = [1, 2, 2, 3, 4, 4, 4]
    stretch = {1: 1, 2: 2, 3: 3, 4: 10}
    X0, X1, PH = 50, 630, 170
    sx = lambda v: X0 + (X1 - X0) * v / 10
    panels = [("Heavy coded as 4", {k: k for k in stretch}, "end"),
              ("Heavy coded as 10", stretch, "start")]
    b, means = [], []
    for i, (title, code, anchor) in enumerate(panels):
        y0 = i * PH
        ya = y0 + 120
        vals = [code[a] for a in answers]
        mean, med = st.mean(vals), st.median(vals)
        means.append(f"{mean:.2f}")
        assert med == 3 and ALCOHOL[int(med) - 1] == chk["ord_median"]
        if i:
            b.append(_l(14, y0, 666, y0, GRID, 1))
        b.append(_t(X0, y0 + 22, title, 15, "start", 700))
        b.append(_l(X0 - 10, ya, X1 + 10, ya, MUTED, 1.5))
        for t in range(11):
            b.append(_l(sx(t), ya, sx(t), ya + 5, MUTED, 1.5))
            b.append(_t(sx(t), ya + 20, t, 12, fill=MUTED))
        for a in range(1, 5):
            b.append(_t(sx(code[a]), ya + 36, ALCOHOL[a - 1], 12, fill=ACCENT if a == 4 else INK,
                        weight=700 if a == 4 else 400))
        seen = {}
        for a in answers:
            k = seen.get(a, 0)
            seen[a] = k + 1
            col = ACCENT if a == 4 else BAR
            b.append(f'<circle cx="{sx(code[a]):.1f}" cy="{ya - 11 - 17 * k:.1f}" r="8" fill="{col}"/>')
        ytop = ya - 64
        b.append(_l(sx(med), ytop, sx(med), ya, INK, 2))
        b.append(_t(sx(med) + 6, ytop - 6, "middle: Moderate", 13, "start", 700))
        b.append(f'<line x1="{sx(mean):.1f}" y1="{ytop}" x2="{sx(mean):.1f}" y2="{ya}" stroke="{ACCENT}" '
                 f'stroke-width="2.5" stroke-dasharray="6 4"/>')
        dx = -6 if anchor == "end" else 6
        b.append(_t(sx(mean) + dx, ytop - 6, f"mean {mean:.2f}", 13, anchor, 700, ACCENT))
    assert means == [chk["ord_mean_a"], chk["ord_mean_b"]]
    W, H = 680, PH * 2
    title = (f"Two number lines with the same seven answers. Heavy coded as 4: mean {means[0]}, middle answer "
             f"Moderate. Heavy coded as 10: mean {means[1]}, middle answer still Moderate.")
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
    sleep, mxmh = data["sleep"], data["mxmh"]
    lark, alc, drinks = larkowl(sleep), alcohol(sleep), drinks_ladder(sleep)
    sheet_svg, sheet_info = fig_sheet(sleep, data["sleep_columns"])
    chk = small_checks()
    write_figures({"03-sheet.svg": sheet_svg, "03-coding.svg": fig_coding(chk)})
    return {
        "survey": levels_summary(data),
        "lark": lark,
        "stream": stream_codes(mxmh),
        "alcohol": alc,
        "anx": anxiety(mxmh),
        "drinks": drinks,
        "temp": temperature(),
        "sheet": mini_sheet(),
        "chk": chk,
        "fig": sheet_info,
    }
