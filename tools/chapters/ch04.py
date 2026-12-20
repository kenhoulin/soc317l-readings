"""Numbers for chapters/04-center-spread.qmd (key ch04). Public data only, summaries only.

variables(data) -> dict, where data comes from load_external() in ../compute.py:
  data["sleep"]  Sleep Study rows (Lock5 SleepStudy.csv, 253 college students)
  data["mxmh"]   Music & Mental Health survey rows (736 respondents)
No class data is used. Nothing here is a row; every value is a string.
Excel column letters are worked out from the real column order of each file, so the formulas
on the page name the columns students will actually see when they open the files.
(The shapes figure for this chapter is made by ch04_shapes.py; its name does not match chNN.py,
so compute.py does not load it.)
"""
import math
import statistics as st
from pathlib import Path

IMAGES = Path(__file__).resolve().parent.parent.parent / "images"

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


# ---------------------------------------------------------------- figure (binned counts only)

INK = "#1f2933"
MUTED = "#4a5560"
GRID = "#d5dbe1"
BAR = "#1f6f8b"
ACCENT = "#8a3d00"
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif\""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, anchor="middle", weight=400, fill=INK, rotate=None):
    rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}"{rot}>{esc(s)}</text>')


def svg_doc(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" {FONT}>\n'
            f'<title>{esc(title)}</title>\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>\n')


def write_figure(name, svg):
    IMAGES.mkdir(exist_ok=True)
    path = IMAGES / name
    if not path.exists() or path.read_text(encoding="utf-8") != svg:
        path.write_text(svg, encoding="utf-8", newline="\n")


def nice_top(m):
    """A round axis top at or above m, with ticks every step."""
    step = 10 ** math.floor(math.log10(m))
    for k in (1, 2, 2.5, 5, 10):
        if m / (step * k) <= 5:
            return step * k * math.ceil(m / (step * k)), step * k
    return step * 10, step * 10


def hist_panel(x, w, counts, edges, title, xticks, xfmt, ymax, ystep, xmax, xmin=0):
    """Bars for counts in bins with the given edges, in a panel at x of width w. Returns (parts, sx)."""
    left, right, top, bottom, H = 62, 14, 62, 62, 320
    x0, x1, y0, y1 = x + left, x + w - right, H - bottom, top

    def sx(v):
        return x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)

    def sy(v):
        return y0 - v / ymax * (y0 - y1)

    o = [text((x0 + x1) / 2, 24, title, 15, weight=700)]
    for t in range(0, ymax + 1, ystep):
        o.append(f'<line x1="{x0:.1f}" y1="{sy(t):.1f}" x2="{x1:.1f}" y2="{sy(t):.1f}" stroke="{GRID}"/>')
        o.append(text(x0 - 8, sy(t) + 4.5, f"{t:,}", 12, "end", fill=MUTED))
    for c, a, b in zip(counts, edges, edges[1:]):
        if c:
            h = max(sy(0) - sy(c), 2)
            o.append(f'<rect x="{sx(a) + 0.5:.1f}" y="{y0 - h:.1f}" width="{sx(b) - sx(a) - 1:.1f}" height="{h:.1f}" fill="{BAR}"/>')
    o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y0:.1f}" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="2"/>')
    for t in xticks:
        o.append(f'<line x1="{sx(t):.1f}" y1="{y0:.1f}" x2="{sx(t):.1f}" y2="{y0 + 5:.1f}" stroke="{INK}"/>')
        o.append(text(sx(t), y0 + 20, xfmt(t), 12, fill=MUTED))
    o.append(text(x0 - 48, (y0 + y1) / 2, "Answers", 13, rotate=-90, fill=MUTED))
    return o, sx, sy, y0, y1


def bpm_figure(bpm, clean, bad):
    n = len(bpm)
    big = max(bpm)
    nb = 20
    wide = 1_000_000_000 / nb
    c1 = [0] * nb
    for v in bpm:
        c1[min(int(v // wide), nb - 1)] += 1
    assert sum(c1) == n
    edges1 = [i * wide for i in range(nb + 1)]
    ymax1, ystep1 = nice_top(max(c1))
    words = {0: "0", 250_000_000: "250 million", 500_000_000: "500 million",
             750_000_000: "750 million", 1_000_000_000: "1 billion"}
    left, sx1, sy1, base, _ = hist_panel(0, 390, c1, edges1, f"All {n} answers", list(words),
                                         lambda t: words[t], ymax1, ystep1, 1_000_000_000)
    for i, c in enumerate(c1):
        if c:
            cx = (sx1(edges1[i]) + sx1(edges1[i + 1])) / 2
            if i == 0:   # the tall first bar hugs the y axis: label it on its right side
                left.append(text(sx1(edges1[1]) + 5, sy1(c) + 14, f"{c:,}", 12, "start", 700))
            else:
                left.append(text(min(cx, 360), sy1(c) - 6, f"{c:,}", 12, weight=700))
    last = max(i for i, c in enumerate(c1) if c)
    left.append(text(sx1(edges1[last]) + 6, base - 22, f"one typo: {commas(big)}", 12, "end", fill=ACCENT))

    width = 20
    lo = int(math.floor(min(clean) / width) * width)
    hi = int(math.ceil((max(clean) + 1) / width) * width)
    edges2 = list(range(lo, hi + 1, width))
    c2 = [0] * (len(edges2) - 1)
    for v in clean:
        c2[int((v - lo) // width)] += 1
    assert sum(c2) == len(clean)
    ymax2, ystep2 = nice_top(max(c2))
    xt = list(range(int(math.ceil(lo / 80) * 80), hi + 1, 80))
    right, sx2, sy2, base2, top2 = hist_panel(390, 390, c2, edges2, "Without the typo", xt, str,
                                             ymax2, ystep2, hi, lo)
    med, mean_c = st.median(clean), st.mean(clean)
    for v, col, dash in ((med, INK, ""), (mean_c, ACCENT, ' stroke-dasharray="6 4"')):
        right.append(f'<line x1="{sx2(v):.1f}" y1="{top2 - 6:.1f}" x2="{sx2(v):.1f}" y2="{base2:.1f}" stroke="{col}" stroke-width="2"{dash}/>')
    # labels sit above the plot area, clear of the y-axis tick labels
    right.append(text(sx2(med) - 4, top2 - 12, f"median {plain(med)}", 12, "end", 700))
    right.append(text(sx2(mean_c) + 4, top2 - 12, f"mean {mean_c:.1f}", 12, "start", 700, ACCENT))
    right.append(text(390 + 62 + (390 - 62 - 14) / 2, 320 - 14, "Beats per minute", 13, fill=MUTED))
    left.append(text(62 + (390 - 62 - 14) / 2, 320 - 14, "Beats per minute", 13, fill=MUTED))
    title = (f"Two histograms of beats per minute. Left: all {n} answers, {c1[0]} in the first bin and "
             f"{c1[last]} at {commas(big)}. Right: the {len(clean)} answers without the typo, "
             f"median {plain(med)} and mean {mean_c:.1f}.")
    svg = svg_doc(780, 320, "\n".join(left + right), title)
    return {"svg": svg, "vars": {
        "n_first_bin": commas(c1[0]), "bin_width": str(width), "clean_min": plain(min(clean)),
        "clean_max": plain(max(clean)), "mode_bin": f"{edges2[c2.index(max(c2))]} to {edges2[c2.index(max(c2))] + width}",
        "mode_bin_n": str(max(c2)),
    }}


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
    fig = bpm_figure(bpm, clean, bad)
    out["bpm"].update(fig["vars"])
    write_figure("04-bpm-typo.svg", fig["svg"])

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
