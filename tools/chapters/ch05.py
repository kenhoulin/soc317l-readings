"""Numbers and figures for chapters/05-charts.qmd and exercises/05-charts.qmd (top-level key ch05).

variables(data) returns strings only. data comes from load_external() in ../compute.py:
  data["sleep"]  Sleep Study rows (Lock5 SleepStudy.csv, 253 college students)
  data["mxmh"]   Music & Mental Health survey rows (736 respondents, self-selected, any age)
  data["sleep_columns"]  the real column order of SleepStudy.csv, for the Excel column letters
Two kinds of result:
  - numbers for the prose (counts, bin edges, percentages), and
  - figures: each chart is drawn here as an inline SVG string from the same numbers, so a chart
    can never disagree with the text. A figure value is a Pandoc raw-HTML inline, written as
    `<svg ...>...</svg>`{=html}, which the {{< var >}} shortcode passes through unchanged.
    For that to work an SVG string must contain no backtick, no double quote and no backslash
    (attributes use single quotes).

Privacy: only summaries leave this file (category counts, histogram bin counts, n, mean, median,
smallest and largest value for the bin arithmetic). No dot plot or scatterplot of the datasets is
drawn, because those show every answer. No class data is used. Everything else is made up for
teaching; charts carry no "made up" label (index.qmd says it once). Standard library only.
"""
import math
import statistics as st
import sys
from pathlib import Path

# ---------------------------------------------------------------- drawing helpers
FONT = "system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif"
INK, MUTED, GRID = "#1f2933", "#4a5560", "#d5dbe1"
BAR, ACCENT, PLUM = "#1f6f8b", "#8a3d00", "#8a1c4f"
PIE_COLORS = ["#1f6f8b", "#8a3d00", "#6b2fa0", "#1b6e3a", "#a3195b", "#5b6770", "#0b4f8a", "#7a5c00"]


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("'", "&#39;").replace('"', "&quot;"))


def num(x):
    """Coordinates: at most one decimal, no trailing .0"""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def text(x, y, s, size=14, anchor="start", weight=None, fill=INK, rotate=False):
    a = f" text-anchor='{anchor}'" if anchor != "start" else ""
    w = f" font-weight='{weight}'" if weight else ""
    r = f" transform='rotate(-90 {num(x)} {num(y)})'" if rotate else ""
    return f"<text x='{num(x)}' y='{num(y)}' font-size='{size}' fill='{fill}'{a}{w}{r}>{esc(s)}</text>"


def line(x1, y1, x2, y2, stroke=INK, width=1.5, dash=None):
    d = f" stroke-dasharray='{dash}'" if dash else ""
    return (f"<line x1='{num(x1)}' y1='{num(y1)}' x2='{num(x2)}' y2='{num(y2)}' stroke='{stroke}' "
            f"stroke-width='{width}'{d}/>")


def rect(x, y, w, h, fill=BAR, stroke=None):
    s = f" stroke='{stroke}' stroke-width='1.5'" if stroke else ""
    return f"<rect x='{num(x)}' y='{num(y)}' width='{num(w)}' height='{num(max(h, 0))}' fill='{fill}'{s}/>"


def svg(w, h, body, label):
    out = (f"<svg viewBox='0 0 {w} {h}' role='img' aria-label='{esc(label)}' class='ch05-svg' "
           f"style='width:{w}px;max-width:100%' font-family='{FONT}' xmlns='http://www.w3.org/2000/svg'>"
           f"<rect width='{w}' height='{h}' fill='#ffffff'/>{body}</svg>")
    assert "`" not in out and '"' not in out and "\\" not in out, "SVG must stay YAML- and Pandoc-safe"
    return "`" + out + "`{=html}"


def nice_step(span, target=5):
    """Smallest step of the form 1, 2 or 5 times a power of ten that gives at most target+1 ticks.
    (No 2.5: the axes here are counts or whole dollars.)"""
    k = 10 ** math.floor(math.log10(max(span, 1e-9) / target))
    for m in (1, 2, 5, 10, 20):
        if span / (m * k) <= target + 1:
            return m * k
    return 20 * k


def plain(x):
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.2f}".rstrip("0").rstrip(".")


def commas(x):
    return f"{x:,.0f}"


def wrap(label, width):
    words, lines, cur = label.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def columns(x, y, w, h, cats, vals, title, ytitle, xtitle, ymin=0, ymax=None, step=None,
            money=False, colors=None, wrapw=13, gap=0.38, value_labels=True):
    """Column chart (vertical bars with gaps) in the box x, y, w, h. Returns SVG body."""
    top = max(vals) if ymax is None else ymax
    if step is None:
        step = nice_step(top - ymin)
    if ymax is None:
        top = ymin + math.ceil((max(vals) - ymin) / step - 1e-9) * step
    L, R, T, B = x + 70, x + w - 14, y + 52, y + h - 62
    sy = lambda v: B - (v - ymin) / (top - ymin) * (B - T)
    fmt = (lambda v: "$" + commas(v)) if money else plain
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700)]
    v = ymin
    while v <= top + 1e-9:
        out.append(line(L, sy(v), R, sy(v), GRID, 1))
        out.append(text(L - 8, sy(v) + 5, fmt(v), 13, "end"))
        v += step
    band = (R - L) / len(cats)
    bw = band * (1 - gap)
    for i, (c, val) in enumerate(zip(cats, vals)):
        bx = L + i * band + (band - bw) / 2
        out.append(rect(bx, sy(val), bw, B - sy(val), colors[i] if colors else BAR))
        if value_labels:
            out.append(text(bx + bw / 2, sy(val) - 6, fmt(val), 13, "middle", 700))
        for j, ln in enumerate(wrap(c, wrapw)):
            out.append(text(bx + bw / 2, B + 18 + 16 * j, ln, 13, "middle"))
    out.append(line(L, B, R, B, INK, 2))
    out.append(line(L, T - 6, L, B, INK, 1.5))
    out.append(text(x + 18, (T + B) / 2, ytitle, 13, "middle", None, MUTED, rotate=True))
    out.append(text((L + R) / 2, y + h - 8, xtitle, 13, "middle", None, MUTED))
    return "".join(out)


def hbars(x, y, w, h, cats, vals, title, xtitle, labelw=210):
    """Bar chart with horizontal bars: good for long category names."""
    step = nice_step(max(vals))
    top = math.ceil(max(vals) / step - 1e-9) * step
    L, R, T, B = x + labelw, x + w - 40, y + 40, y + h - 46
    sx = lambda v: L + v / top * (R - L)
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700)]
    v = 0
    while v <= top + 1e-9:
        out.append(line(sx(v), T, sx(v), B, GRID, 1))
        out.append(text(sx(v), B + 18, plain(v), 13, "middle"))
        v += step
    band = (B - T) / len(cats)
    bh = band * 0.64
    for i, (c, val) in enumerate(zip(cats, vals)):
        by = T + i * band + (band - bh) / 2
        out.append(rect(L, by, sx(val) - L, bh))
        out.append(text(L - 8, by + bh / 2 + 5, c, 13, "end"))
        out.append(text(sx(val) + 6, by + bh / 2 + 5, plain(val), 13, "start", 700))
    out.append(line(L, T, L, B, INK, 2))
    out.append(text((L + R) / 2, y + h - 8, xtitle, 13, "middle", None, MUTED))
    return "".join(out)


def histogram(x, y, w, h, edges, counts, title, xtitle, ytitle, marks=None, mini=False, fill=BAR):
    """Histogram: bars touch, the horizontal axis is a number line with the bin edges marked.
    marks: list of (value, label, color, dash) drawn as vertical lines with a legend at the top right."""
    step = nice_step(max(counts))
    top = math.ceil(max(counts) / step - 1e-9) * step
    if mini:
        L, R, T, B = x + 34, x + w - 14, y + 34, y + h - 48
    else:
        L, R, T, B = x + 62, x + w - 18, y + 52, y + h - 52
    sy = lambda v: B - v / top * (B - T)
    sx = lambda v: L + (v - edges[0]) / (edges[-1] - edges[0]) * (R - L)
    out = [text(x + w / 2, y + 22, title, 14 if mini else 15, "middle", 700)]
    if not mini:
        v = 0
        while v <= top + 1e-9:
            out.append(line(L, sy(v), R, sy(v), GRID, 1))
            out.append(text(L - 8, sy(v) + 5, plain(v), 13, "end"))
            v += step
    for i, c in enumerate(counts):
        bx, bx2 = sx(edges[i]), sx(edges[i + 1])
        out.append(rect(bx, sy(c), bx2 - bx, B - sy(c), fill, "#ffffff"))
    out.append(line(L, B, R, B, INK, 2))
    if not mini:
        out.append(line(L, T - 6, L, B, INK, 1.5))
        for e in edges:
            out.append(line(sx(e), B, sx(e), B + 5, INK, 1.5))
            out.append(text(sx(e), B + 20, plain(e), 13, "middle"))
        out.append(text(x + 18, (T + B) / 2, ytitle, 13, "middle", None, MUTED, rotate=True))
    if mini:                          # a sketch: axis titles but no tick numbers; the note goes underneath
        out.append(line(L, T - 4, L, B, INK, 1.5))
        out.append(text(x + 20, (T + B) / 2, "Count", 13, "middle", None, MUTED, rotate=True))
        out.append(text((L + R) / 2, B + 17, "Value", 13, "middle", None, MUTED))
    out.append(text((L + R) / 2 if not mini else x + w / 2, y + h - 8, xtitle, 13, "middle", None,
                    MUTED if not mini else INK))
    for j, (val, label, color, dash) in enumerate(marks or []):
        out.append(line(sx(val), T - 4, sx(val), B, color, 3, dash))
        ly = T + 8 + 22 * j
        out.append(line(R - 150, ly, R - 118, ly, color, 3, dash))
        out.append(text(R - 110, ly + 5, label, 13, "start", 700, color))
    if not mini:                      # count labels last, on a white halo, so a marked line never hides one
        for i, c in enumerate(counts):
            if c > 0:
                lab = text((sx(edges[i]) + sx(edges[i + 1])) / 2, sy(c) - 6, plain(c), 13, "middle", 700)
                out.append(lab.replace("<text ", "<text stroke='#ffffff' stroke-width='4' paint-order='stroke' ", 1))
    return "".join(out)


def mini_hist(x, y, w, h, edges, counts, title, lo, hi, xticks, xtitle, ytitle):
    """Compact histogram for a small panel: fixed horizontal range lo..hi, its own count scale, no count labels."""
    step = nice_step(max(counts))
    top = math.ceil(max(counts) / step - 1e-9) * step
    L, R, T, B = x + 48, x + w - 12, y + 42, y + h - 58
    sy = lambda v: B - v / top * (B - T)
    sx = lambda v: L + (v - lo) / (hi - lo) * (R - L)
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700)]
    v = 0
    while v <= top + 1e-9:
        out.append(line(L, sy(v), R, sy(v), GRID, 1))
        out.append(text(L - 6, sy(v) + 4, plain(v), 12, "end"))
        v += step
    thin = (R - L) * (edges[1] - edges[0]) / (hi - lo) < 5
    for i, c in enumerate(counts):
        if c > 0:
            bx, bx2 = sx(edges[i]), sx(edges[i + 1])
            out.append(rect(bx, sy(c), bx2 - bx, B - sy(c), BAR, None if thin else "#ffffff"))
    out.append(line(L, B, R, B, INK, 2))
    out.append(line(L, T - 6, L, B, INK, 1.5))
    for t in xticks:
        out.append(line(sx(t), B, sx(t), B + 5, INK, 1.5))
        out.append(text(sx(t), B + 20, plain(t), 12, "middle"))
    out.append(text(x + 14, (T + B) / 2, ytitle, 12, "middle", None, MUTED, rotate=True))
    out.append(text((L + R) / 2, y + h - 10, xtitle, 12, "middle", None, MUTED))
    return "".join(out)


def dotplot(x, y, w, h, values, title, xtitle, lo, hi, step, r=7, color=BAR):
    L, R, B = x + 30, x + w - 30, y + h - 52
    sx = lambda v: L + (v - lo) / (hi - lo) * (R - L)
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700), line(L - 10, B, R + 10, B, INK, 2)]
    v = lo
    while v <= hi + 1e-9:
        out.append(line(sx(v), B, sx(v), B + 5, INK, 1.5))
        out.append(text(sx(v), B + 20, plain(v), 13, "middle"))
        v += step
    seen = {}
    for val in sorted(values):
        k = seen.get(val, 0)
        seen[val] = k + 1
        out.append(f"<circle cx='{num(sx(val))}' cy='{num(B - r - 3 - k * (2 * r + 2))}' r='{r}' "
                   f"fill='{color}' stroke='#ffffff' stroke-width='1.5'/>")
    out.append(text((L + R) / 2, y + h - 8, xtitle, 13, "middle", None, MUTED))
    return "".join(out)


def pie(x, y, w, h, labels, vals, title, r=None, wrapw=16):
    """Pie chart with the category names beside the slices and no numbers (on purpose).
    A label that would sit on top of an earlier one is pushed further out from the centre."""
    cx, cy = x + w / 2, y + h / 2 + 16
    r = r or min(w, h) / 2 - 70
    total = sum(vals)
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700)]
    boxes = []
    a = -math.pi / 2
    for i, (lab, val) in enumerate(zip(labels, vals)):
        if val <= 0:
            continue
        b = a + 2 * math.pi * val / total
        x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
        big = 1 if (b - a) > math.pi else 0
        out.append(f"<path d='M{num(cx)} {num(cy)} L{num(x1)} {num(y1)} A{num(r)} {num(r)} 0 {big} 1 "
                   f"{num(x2)} {num(y2)} Z' fill='{PIE_COLORS[i % len(PIE_COLORS)]}' stroke='#ffffff' stroke-width='2'/>")
        m = (a + b) / 2
        anchor = "start" if math.cos(m) > 0.15 else "end" if math.cos(m) < -0.15 else "middle"
        lines = wrap(lab, wrapw)
        tw = 7.4 * max(len(ln) for ln in lines)
        for push in range(6):
            lx, ly = cx + (r + 12 + 16 * push) * math.cos(m), cy + (r + 12 + 16 * push) * math.sin(m)
            ly += 5 - (len(lines) - 1) * 8 + (8 if math.sin(m) > 0.6 else -4 if math.sin(m) < -0.6 else 0)
            x0 = lx if anchor == "start" else lx - tw if anchor == "end" else lx - tw / 2
            box = (x0 - 4, ly - 13, x0 + tw + 4, ly + 16 * (len(lines) - 1) + 4)
            if not any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in boxes):
                break
        boxes.append(box)
        for j, ln in enumerate(lines):
            out.append(text(lx, ly + 16 * j, ln, 13, anchor))
        a = b
    return "".join(out)


def scatter(x, y, w, h, xs, ys, title, xtitle, ytitle, xmax, ymax, xstep, ystep, money_y=False):
    L, R, T, B = x + 70, x + w - 20, y + 44, y + h - 52
    sx = lambda v: L + v / xmax * (R - L)
    sy = lambda v: B - v / ymax * (B - T)
    out = [text(x + w / 2, y + 22, title, 15, "middle", 700)]
    v = 0
    while v <= ymax + 1e-9:
        out.append(line(L, sy(v), R, sy(v), GRID, 1))
        out.append(text(L - 8, sy(v) + 5, ("$" + commas(v)) if money_y else plain(v), 13, "end"))
        v += ystep
    v = 0
    while v <= xmax + 1e-9:
        out.append(line(sx(v), B, sx(v), B + 5, INK, 1.5))
        out.append(text(sx(v), B + 20, plain(v), 13, "middle"))
        v += xstep
    out.append(line(L, B, R, B, INK, 2))
    out.append(line(L, T - 6, L, B, INK, 1.5))
    for a, b in zip(xs, ys):
        out.append(f"<circle cx='{num(sx(a))}' cy='{num(sy(b))}' r='6' fill='{BAR}' stroke='#ffffff' stroke-width='1.5'/>")
    out.append(text(x + 18, (T + B) / 2, ytitle, 13, "middle", None, MUTED, rotate=True))
    out.append(text((L + R) / 2, y + h - 8, xtitle, 13, "middle", None, MUTED))
    return "".join(out)


def badge(x, y, n):
    return (f"<circle cx='{num(x)}' cy='{num(y)}' r='11' fill='{ACCENT}'/>"
            + text(x, y + 5, str(n), 13, "middle", 700, "#ffffff"))


# ---------------------------------------------------------------- histogram arithmetic
NEAT = [0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000]


def neat_width(raw):
    """The neat number closest to raw (closest as a ratio)."""
    return min(NEAT, key=lambda c: abs(math.log(c / raw)))


def make_bins(vals, width, start=None):
    """Bins [edge, edge + width): the lower edge is in the bin, the upper edge is not."""
    # Edges are lo + i * width, rounded, and the bin index is rounded before flooring, so a value
    # that sits exactly on an edge (8.0 with 0.2-wide bins) lands in the bin it starts, not the one
    # below: repeated float addition would otherwise drift.
    lo = round(math.floor(round(min(vals) / width, 9)) * width, 10) if start is None else start
    idx = lambda v: math.floor(round((v - lo) / width, 9))
    k = idx(max(vals)) + 1
    edges = [round(lo + i * width, 10) for i in range(k + 1)]
    counts = [0] * k
    for v in vals:
        counts[idx(v)] += 1
    assert sum(counts) == len(vals)
    return edges, counts


def bin_plan(vals):
    n = len(vals)
    k = math.ceil(math.sqrt(n))
    rng = max(vals) - min(vals)
    raw = rng / k
    width = neat_width(raw)
    edges, counts = make_bins(vals, width)
    return {"n": n, "k": k, "rng": rng, "raw": raw, "width": width, "edges": edges, "counts": counts}


def bin_label(edges, i):
    return f"{plain(edges[i])} up to {plain(edges[i + 1])}"


def bins_sentence(edges, counts, unit):
    return "; ".join(f"{bin_label(edges, i)} {unit}: {c}" for i, c in enumerate(counts))


def shape_word(vals):
    """A plain description from the mean, median and SD. A rule of thumb for the prose, not a test."""
    m, med, sd = st.mean(vals), st.median(vals), st.stdev(vals)
    z = (m - med) / sd if sd else 0
    # tail length on each side of the median; a long thin tail counts even when the mean barely moves
    right, left = max(vals) - med, med - min(vals)
    if z > 0.15 or (z > 0 and left > 0 and right / left >= 2.5):
        return "skewed to the right"
    if z < -0.15 or (z < 0 and right > 0 and left / right >= 2.5):
        return "skewed to the left"
    return "roughly symmetric"


def second_peak(counts):
    """Index of a second peak, or None. A second peak is a bin that (a) is a local high point,
    (b) holds at least 5 percent of the values, and (c) is separated from the tallest bin by a
    valley whose lowest bin is at most half as tall as it. Returns (peak index, valley index)."""
    n, top = sum(counts), counts.index(max(counts))
    best = None
    for i, c in enumerate(counts):
        if i == top or c < 0.05 * n:
            continue
        left = counts[i - 1] if i > 0 else -1
        right = counts[i + 1] if i < len(counts) - 1 else -1
        if c < left or c < right:
            continue
        lo, hi = (top + 1, i) if i > top else (i + 1, top)
        between = counts[lo:hi]
        if between and min(between) <= c / 2 and (best is None or c > counts[best[0]]):
            best = (i, lo + between.index(min(between)))
    return best


def describe_shape(plan, vals, unit):
    """One or two sentences that say what the histogram shows, written from the bin counts."""
    edges, counts = plan["edges"], plan["counts"]
    top = counts.index(max(counts))
    sp = second_peak(counts)
    if sp is None:
        return (f"The bars rise to one peak, at {bin_label(edges, top)} {unit}, and the shape is "
                f"{shape_word(vals)}.")
    i, v = sp
    side = "high" if i > top else "low"
    return (f"The main peak is at {bin_label(edges, top)} {unit}. Moving away from it, the bars fall to "
            f"{counts[v]} in the bin {bin_label(edges, v)}, and then rise again to {counts[i]} in the bin "
            f"{bin_label(edges, i)}. That is a second, smaller peak: a separate cluster of people with "
            f"{side} values. So this is not a simple one-peak shape with a tail. Section 2 said that two "
            f"peaks appear when two different groups are mixed together, and that is the likely reading here.")


# ---------------------------------------------------------------- made-up teaching data
FLYER = {"last": 1180, "this": 1240, "start": 1160}                 # monthly rent, one made-up unit
WATCH = (["Watch party", "At the stadium", "At home", "Did not watch"], [18, 14, 12, 6])   # nominal: largest first
SEVEN = [0, 1, 1, 2, 2, 3, 20]                                     # the seven friends of chapter 04
WALK = [6, 7, 8, 9, 10, 11, 12, 12, 13, 14, 15, 15, 16, 18, 19, 21, 22, 24, 27, 29]
TACOS = (["Migas", "Bean and cheese", "Bacon and egg", "Potato and egg", "Chorizo and egg"], [23, 21, 20, 19, 17])
NIGHTS = [0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5]
SPEND = [30, 55, 45, 80, 70, 110, 95, 120, 150, 140, 185, 210]
RENT8 = [1150, 1000, 1050, 1150, 1200, 1210, 1180, 1240]           # same made-up unit, eight lease years
SHAPES = {"Symmetric": [1, 3, 6, 9, 6, 3, 1], "Skewed right": [4, 9, 7, 4, 2, 1, 1],
          "Skewed left": [1, 1, 2, 4, 7, 9, 4]}
EX_FOOD = (["Brisket", "Tacos", "Nachos", "Hot dog", "Pretzel"], [14, 12, 8, 4, 2])
EX_LISTEN = ([0, 30, 60, 90, 120, 150, 180, 210], [2, 5, 9, 7, 4, 2, 1])
EX_FOLLOW = {"a": 400, "b": 420, "start": 380}

ALCOHOL_ORDER = ["Abstain", "Light", "Moderate", "Heavy"]
# Primary streaming service: shorter names for the chart labels (the file's own wording is long)
STREAM_LABEL = {"I do not use a streaming service.": "No streaming service",
                "Other streaming service": "Other service"}
FAR_DRINKS = 14        # "far-out" cut for the drinks prose: this many drinks a week or more


def pct(a, b, d=0):
    return f"{100 * a / b:.{d}f}"


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def variables(data):
    sleep, mxmh = data["sleep"], data["mxmh"]
    out, fig = {}, {}

    # ---- the flyer (made up): two rents, axis cut off at 1,160
    f = FLYER
    diff = f["this"] - f["last"]
    looks = (f["this"] - f["start"]) / (f["last"] - f["start"])
    assert diff == 60 and looks == 4 and abs(100 * diff / f["last"] - 5.08) < 0.01
    # Section 6 (widget): where the axis must start for the second bar to be drawn k times as tall,
    # and the largest start the slider allows. Checked against the constants in the widget script.
    start_for = lambda k: (k * f["last"] - f["this"]) / (k - 1)
    slider_max = 1170
    looks_max = (f["this"] - slider_max) / (f["last"] - slider_max)
    assert start_for(2) == 1120 and start_for(3) == 1150 and start_for(4) == f["start"] and looks_max == 7
    js = Path(__file__).resolve().parent.parent.parent / "widgets" / "ch05-axis-explorer.js"
    if js.is_file():
        src = js.read_text(encoding="utf-8")
        for needle in (f"LAST = {f['last']}, THIS = {f['this']}", f"MAX = {slider_max}", f"FLYER = {f['start']}"):
            assert needle in src, "widgets/ch05-axis-explorer.js no longer matches ch05.py: " + needle
    out["flyer"] = {"twice_start": commas(start_for(2)), "thrice_start": commas(start_for(3)),
                    "slider_max": commas(slider_max), "looks_max": plain(looks_max),
                    "last": commas(f["last"]), "this": commas(f["this"]), "start": commas(f["start"]),
                    "diff": str(diff), "pct": pct(diff, f["last"]), "pct1": pct(diff, f["last"], 1),
                    "looks": plain(looks), "ratio": f"{f['this'] / f['last']:.2f}",
                    "h_last": str(f["last"] - f["start"]), "h_this": str(f["this"] - f["start"])}
    cats = ["Last year", "This year"]
    fl = columns(0, 0, 320, 330, cats, [f["last"], f["this"]], "RENT IS EXPLODING", "Monthly rent",
                 "Lease year (same unit)", ymin=f["start"], ymax=1260, step=20, money=True,
                 colors=[MUTED, ACCENT])
    fig["flyer"] = svg(320, 330, fl,
                       f"Flyer chart titled RENT IS EXPLODING. Two bars: last year ${commas(f['last'])} "
                       f"and this year ${commas(f['this'])}. The vertical axis starts at ${commas(f['start'])}, "
                       f"so the second bar is drawn {plain(looks)} times as tall as the first.")
    honest = columns(320, 0, 320, 330, cats, [f["last"], f["this"]], "The same rents, axis from $0",
                     "Monthly rent", "Lease year (same unit)", ymin=0, ymax=1400, step=200, money=True,
                     colors=[MUTED, ACCENT])
    fl2 = columns(0, 0, 320, 330, cats, [f["last"], f["this"]], "The flyer: axis from $1,160", "Monthly rent",
                  "Lease year (same unit)", ymin=f["start"], ymax=1260, step=20, money=True,
                  colors=[MUTED, ACCENT])
    fig["flyer_pair"] = svg(640, 330, fl2 + honest,
                            f"Two charts of the same rents, ${commas(f['last'])} and ${commas(f['this'])}. "
                            f"Left: the axis starts at ${commas(f['start'])} and the second bar looks "
                            f"{plain(looks)} times as tall. Right: the axis starts at $0 and the bars are nearly the same height.")

    # ---- anatomy of a chart (made up)
    wc, wv = WATCH
    assert sum(wv) == 50 and wv == sorted(wv, reverse=True)
    body = columns(24, 0, 416, 340, wc, wv, "Where 50 friends watched the Texas game",
                   "Number of friends", "Where they watched")
    # markers: 1 beside the title, 2 beside the horizontal axis title, 3 above the vertical axis title
    # (the unit), 4 beside the 0 where the scale starts
    body += badge(16, 17, 1) + badge(178, 327, 2) + badge(42, 78, 3) + badge(60, 274, 4)
    notes = [("1", "Title", "What was counted, and for whom?"),
             ("2", "Axes", "Which variable is on each axis?"),
             ("3", "Units", "Friends, dollars, percent?"),
             ("4", "Scale", "Where does it start? Are the steps even?")]
    for i, (n, head, q) in enumerate(notes):
        yy = 70 + i * 66
        body += badge(462, yy, n) + text(480, yy + 5, head, 14, "start", 700)
        for j, ln in enumerate(wrap(q, 22)):
            body += text(480, yy + 24 + 16 * j, ln, 13, "start", None, MUTED)
    fig["anatomy"] = svg(640, 340, body,
                         "Column chart: where 50 friends watched the Texas game. "
                         + ", ".join(f"{c} {v}" for c, v in zip(wc, wv))
                         + ". Numbered markers point to the title, the two axes, the units and the scale, which starts at 0.")
    out["watch"] = {"n": str(sum(wv)), "top": wc[wv.index(max(wv))], "top_n": str(max(wv)),
                    "top_pct": pct(max(wv), sum(wv))}

    # ---- dot plot of the seven friends (chapter 04)
    fig["dots7"] = svg(640, 170, dotplot(0, 0, 640, 170, SEVEN, "Live shows since August: seven friends",
                                         "Number of shows", 0, 20, 2),
                       "Dot plot of seven values on a number line from 0 to 20: one dot at 0, two at 1, "
                       "two at 2, one at 3 and one far to the right at 20.")

    # ---- the hand-worked list of 20 walking times
    wp = bin_plan(WALK)
    assert wp["n"] == 20 and wp["k"] == 5 and wp["rng"] == 23 and abs(wp["raw"] - 4.6) < 1e-9
    assert wp["width"] == 5 and wp["edges"] == [5, 10, 15, 20, 25, 30] and wp["counts"] == [4, 6, 5, 3, 2]
    assert min(WALK) == 6 and max(WALK) == 29 and st.median(WALK) == 14.5 and st.mean(WALK) == 15.4
    out["walk"] = {"n": "20", "min": "6", "max": "29", "range": "23", "k": "5", "raw": "4.6", "width": "5",
                   "mean": plain(st.mean(WALK)), "median": plain(st.median(WALK))}
    d = dotplot(0, 0, 640, 170, WALK, "Dot plot: minutes from front door to first class, 20 friends",
                "Minutes", 5, 30, 5)
    hh = histogram(0, 170, 640, 290, wp["edges"], wp["counts"],
                   "Histogram: the same 20 friends, in bins 5 minutes wide", "Minutes", "Number of friends")
    fig["walk"] = svg(640, 460, d + hh,
                      "Top: dot plot of 20 walking times from 6 to 29 minutes. Bottom: histogram of the same "
                      "values. " + bins_sentence(wp["edges"], wp["counts"], "minutes") + ".")

    # ---- three shapes (made up)
    body = ""
    for i, (name, counts) in enumerate(SHAPES.items()):
        body += histogram(i * 213, 0, 213, 220, list(range(len(counts) + 1)), counts, name,
                          ["Mean near median", "Mean above median", "Mean below median"][i], "", mini=True)
    fig["shapes"] = svg(640, 220, body,
                        "Three small sketches of histograms, with the axes titled Value and Count and no "
                        "tick numbers. Symmetric: one peak in the middle, both sides alike. "
                        "Skewed right: peak on the left and a long tail to the right. Skewed left: peak on the "
                        "right and a long tail to the left.")

    # ---- pie against bars (made up)
    tc, tv = TACOS
    assert sum(tv) == 100 and tv == sorted(tv, reverse=True)
    body = pie(0, 0, 340, 300, tc, tv, "As a pie", r=80, wrapw=11)
    body += hbars(340, 0, 300, 300, tc, tv, "As a bar chart", "Number of orders", labelw=118)
    fig["tacos"] = svg(640, 300, body,
                       "The same 100 breakfast taco orders drawn twice. Left: a pie with five slices of "
                       "nearly equal size and no numbers. Right: a bar chart. "
                       + ", ".join(f"{c} {v}" for c, v in zip(tc, tv)) + ".")
    out["tacos"] = {"n": "100", "a": tc[1], "a_n": str(tv[1]), "b": tc[2], "b_n": str(tv[2])}

    # ---- scatterplot preview (made up)
    assert len(NIGHTS) == len(SPEND) == 12
    fig["scatter"] = svg(520, 330, scatter(0, 0, 520, 330, NIGHTS, SPEND,
                                           "Nights out and weekend spending: 12 friends",
                                           "Nights out in a typical week", "Weekend spending", 5.5, 250, 1, 50, True),
                         "Scatterplot of 12 friends. Horizontal axis: nights out per week, 0 to 5. Vertical "
                         "axis: weekend spending, $0 to $250. The dots rise from lower left to upper right: friends "
                         "who go out more nights tend to spend more.")

    # ---- cherry-picked range (made up)
    r8 = RENT8
    assert r8[6] == FLYER["last"] and r8[7] == FLYER["this"] and min(r8) == r8[1]
    since2, since1 = 100 * (r8[7] - r8[1]) / r8[1], 100 * (r8[7] - r8[0]) / r8[0]
    assert round(since2) == 24 and round(since1) == 8
    out["rent8"] = {"y1": commas(r8[0]), "y2": commas(r8[1]), "y8": commas(r8[7]),
                    "since2": f"{since2:.0f}", "since1": f"{since1:.0f}"}
    left = columns(0, 0, 250, 320, ["Year 2", "Year 8"], [r8[1], r8[7]], "The flyer: two years", "Monthly rent",
                   "Lease year", ymax=1400, step=200, money=True, colors=[MUTED, ACCENT], wrapw=8)
    fig["cherry"] = svg(640, 320, left + columns(250, 0, 390, 320, [str(i) for i in range(1, 9)], r8, "All eight years",
                                               "Monthly rent", "Lease year", ymax=1400, step=200,
                                               money=True, colors=[BAR, MUTED, BAR, BAR, BAR, BAR, BAR, ACCENT],
                                               gap=0.25, value_labels=False),
                        f"Two column charts of the rent for one unit. Left: only year 2 (${commas(r8[1])}) and "
                        f"year 8 (${commas(r8[7])}), a rise of {since2:.0f} percent. Right: all eight years: "
                        + ", ".join("$" + commas(v) for v in r8)
                        + f". Year 2 was the lowest year. From year 1 the rise is {since1:.0f} percent.")

    # ---- pictures scaled both ways (made up)
    body = text(320, 22, "Tickets sold: this picture doubles the number and quadruples the ink", 15, "middle", 700)
    body += rect(150, 106, 60, 60, MUTED) + rect(330, 46, 120, 120, ACCENT)
    body += text(180, 188, "100 tickets", 13, "middle") + text(390, 188, "200 tickets", 13, "middle")
    body += text(180, 206, "60 by 60", 13, "middle", None, MUTED) + text(390, 206, "120 by 120: four times the area", 13, "middle", None, MUTED)
    fig["squares"] = svg(640, 220, body,
                         "Two squares stand for ticket sales. The square for 200 tickets is twice as wide and "
                         "twice as tall as the square for 100 tickets, so it covers four times the area.")

    # ================================================================ public datasets (summaries only)
    # Primary streaming service (Music & Mental Health survey): nominal. Horizontal bars, largest first.
    streams = [r["Primary streaming service"].strip() for r in mxmh if r["Primary streaming service"].strip() != ""]
    kinds = sorted(set(streams))
    sc = sorted(((streams.count(k), k) for k in kinds), reverse=True)
    s_labels, s_counts = [STREAM_LABEL.get(k, k) for _c, k in sc], [c for c, _k in sc]
    assert len(set(s_counts)) == len(s_counts), "a tie in the stream counts would make the order ambiguous"
    out["stream"] = {"n": str(len(streams)), "n_all": str(len(mxmh)), "n_blank": str(len(mxmh) - len(streams)),
                     "n_categories": str(len(kinds)),
                     "top": s_labels[0], "top_n": str(s_counts[0]), "top_pct": pct(s_counts[0], len(streams)),
                     "second": s_labels[1], "second_n": str(s_counts[1]),
                     "fourth": s_labels[3], "fourth_n": str(s_counts[3]),
                     "fifth": s_labels[4], "fifth_n": str(s_counts[4]),
                     "last": s_labels[-1], "last_n": str(s_counts[-1]),
                     "rest_n": str(len(streams) - s_counts[0])}
    fig["stream_bar"] = svg(640, 330, hbars(0, 0, 640, 330, s_labels, s_counts,
                                            "Main streaming service of music survey respondents", "Number of respondents",
                                            labelw=170),
                            "Bar chart of the main streaming service of music survey respondents, largest first: "
                            + ", ".join(f"{a} {c}" for a, c in zip(s_labels, s_counts)) + ".")
    fig["stream_pie"] = svg(520, 330, pie(0, 0, 520, 330, s_labels, s_counts, "The same answers as a pie (no numbers)"),
                            f"Pie chart of the same answers with {len(kinds)} slices and no numbers. "
                            f"{s_labels[0]} is by far the largest slice; {s_labels[3]} and {s_labels[4]} are almost the same size.")

    # AlcoholUse (Sleep Study): ordinal. Columns in the order of the scale.
    au = [r["AlcoholUse"].strip() for r in sleep if r["AlcoholUse"].strip() != ""]
    a_counts = [au.count(c) for c in ALCOHOL_ORDER]
    assert sum(a_counts) == len(au), "an AlcoholUse answer is not in ALCOHOL_ORDER"
    atop = ALCOHOL_ORDER[a_counts.index(max(a_counts))]
    hi2 = a_counts[2] + a_counts[3]
    # the median answer, by position in the order of the scale
    srt = sorted(au, key=ALCOHOL_ORDER.index)
    amed = srt[(len(srt) - 1) // 2]
    assert srt[(len(srt) - 1) // 2] == srt[len(srt) // 2], "an even split between two answers: reword the prose"
    out["alcohol"] = {"n": str(len(au)), "top": atop, "top_n": str(max(a_counts)),
                      "hi2_n": str(hi2), "hi2_pct": pct(hi2, len(au)),
                      "low_n": str(a_counts[0]), "low_pct": pct(a_counts[0], len(au)),
                      "median": amed}
    fig["alcohol"] = svg(560, 330, columns(0, 0, 560, 330, ALCOHOL_ORDER, a_counts,
                                           "Alcohol use of Sleep Study students",
                                           "Number of students", "Answer, from least to most"),
                         "Column chart, in the order of the scale: "
                         + ", ".join(f"{c} {v}" for c, v in zip(ALCOHOL_ORDER, a_counts)) + ".")

    # AverageSleep (Sleep Study): ratio, continuous. Bins from the method in section 3.
    sl = [float(r["AverageSleep"]) for r in sleep if r["AverageSleep"].strip() != ""]
    sp = bin_plan(sl)
    stop = sp["counts"].index(max(sp["counts"]))
    sl_mean, sl_med = st.mean(sl), st.median(sl)
    out["avgsleep"] = {
        "n": str(sp["n"]), "min": f"{min(sl):.2f}", "max": f"{max(sl):.2f}", "range": f"{sp['rng']:.2f}",
        "sqrt_n": f"{math.sqrt(sp['n']):.2f}", "k": str(sp["k"]), "raw": f"{sp['raw']:.2f}",
        "width": plain(sp["width"]), "start": plain(sp["edges"][0]), "end": plain(sp["edges"][-1]),
        "nbins": str(len(sp["counts"])), "first_bin": bin_label(sp["edges"], 0),
        "first_n": str(sp["counts"][0]),
        "top_bin": bin_label(sp["edges"], stop), "top_n": str(sp["counts"][stop]),
        "top_pct": pct(sp["counts"][stop], sp["n"]),
        "mean": f"{sl_mean:.2f}", "median": f"{sl_med:.2f}", "shape": shape_word(sl),
        "shape_sentence": describe_shape(sp, sl, "hours"),
        "compare": "above" if sl_mean - sl_med > 0.05 else "below" if sl_med - sl_mean > 0.05 else "about the same as",
        "under_n": str(sum(1 for v in sl if v < sp["edges"][stop + 1])),
        "under_edge": plain(sp["edges"][stop + 1]),
    }
    out["avgsleep"]["under_pct"] = pct(int(out["avgsleep"]["under_n"]), sp["n"])
    if out["avgsleep"]["shape"] != "roughly symmetric":
        print("ch05.py: WARNING: AverageSleep is no longer roughly symmetric. "
              "Review section 4 of chapters/05-charts.qmd.", file=sys.stderr)
    fig["avgsleep"] = svg(640, 340, histogram(0, 0, 640, 340, sp["edges"], sp["counts"],
                                              "Average nightly sleep of Sleep Study students",
                                              "Hours of sleep", "Number of students"),
                          f"Histogram of average nightly sleep for {sp['n']} students in bins {plain(sp['width'])} hours wide. "
                          + bins_sentence(sp["edges"], sp["counts"], "hours") + ".")

    # Same AverageSleep values, three bin widths: too narrow, the section 3 width, too wide. One shared horizontal range.
    bw_lo, bw_hi = 3, 12
    bw_widths = [0.2, sp["width"], 3]
    bw_body, bw_parts = [], []
    for i, wd in enumerate(bw_widths):
        be, bc = make_bins(sl, wd, bw_lo)
        assert sum(bc) == sp["n"] and be[-1] <= bw_hi + 1e-9
        bw_body.append(mini_hist(i * 253, 0, 253, 300, be, bc, f"Bins {plain(wd)} hours wide", bw_lo, bw_hi,
                                 [3, 6, 9, 12], "Hours of sleep", "Students"))
        bw_parts.append(f"bins {plain(wd)} hours wide, {len([c for c in bc if c])} bins with students, tallest bar {max(bc)}")
    fig["binwidths"] = svg(760, 300, "".join(bw_body),
                           f"Three histograms of the same {sp['n']} students’ average nightly sleep, with the same horizontal range: "
                           + "; ".join(bw_parts) + ".")

    # Drinks (Sleep Study): ratio, whole numbers, long thin tail to the right. Mean and median drawn on the chart.
    dr = [float(r["Drinks"]) for r in sleep if r["Drinks"].strip() != ""]
    dp = bin_plan(dr)
    d_mean, d_med = st.mean(dr), st.median(dr)
    dtop = dp["counts"].index(max(dp["counts"]))
    out["drinks"] = {
        "n": str(dp["n"]), "k": str(dp["k"]), "width": plain(dp["width"]), "nbins": str(len(dp["counts"])),
        "start": plain(dp["edges"][0]), "end": plain(dp["edges"][-1]),
        "top_bin": bin_label(dp["edges"], dtop), "top_n": str(dp["counts"][dtop]),
        "top_pct": pct(dp["counts"][dtop], dp["n"]),
        "mean": f"{d_mean:.2f}", "median": plain(d_med), "shape": shape_word(dr),
        "compare": "above" if d_mean - d_med > 0.005 else "below" if d_med - d_mean > 0.005 else "about the same as",
        "far_cut": str(FAR_DRINKS), "far_n": str(sum(1 for v in dr if v >= FAR_DRINKS)),
        "max": plain(max(dr)),
        "col": col_letter(data["sleep_columns"].index("Drinks")),
    }
    if out["drinks"]["shape"] != "skewed to the right":
        print("ch05.py: WARNING: Drinks is no longer skewed right. "
              "Review section 4 of chapters/05-charts.qmd.", file=sys.stderr)
    fig["drinks"] = svg(640, 340, histogram(0, 0, 640, 340, dp["edges"], dp["counts"],
                                            "Drinks in a typical week, Sleep Study students", "Drinks per week",
                                            "Number of students",
                                            marks=[(d_med, "Median " + plain(d_med), INK, "6 4"),
                                                   (d_mean, f"Mean {d_mean:.2f}", ACCENT, None)]),
                        f"Histogram of drinks per week for {dp['n']} students in bins {plain(dp['width'])} drinks wide. "
                        + bins_sentence(dp["edges"], dp["counts"], "drinks")
                        + f". A dashed line marks the median, {plain(d_med)}, and a solid line marks the mean, {d_mean:.2f}.")

    # Excel: the Sleep Study file as students download it (sheet SleepStudy, header in row 1)
    last = len(sleep) + 1
    e = col_letter(data["sleep_columns"].index("AlcoholUse"))
    b = col_letter(data["sleep_columns"].index("Drinks"))
    z = col_letter(data["sleep_columns"].index("AverageSleep"))
    xl = {"countif": f"=COUNTIF(SleepStudy!${e}$2:${e}${last},A2)", "sum": f"=SUM(B2:B{len(ALCOHOL_ORDER) + 1})",
          "drinks_range": f"{b}1:{b}{last}", "sleep_range": f"{z}1:{z}{last}"}
    out["xl"] = {k: v.replace("$", "&#36;") for k, v in xl.items()}
    out["xl"]["last_row"] = str(last)
    out["xl"]["alc_col"] = e
    out["xl"]["drinks_col"] = b
    out["xl"]["sleep_col"] = z
    out["xl"]["n"] = str(len(sleep))
    out["xl"]["last_cat_row"] = str(len(ALCOHOL_ORDER) + 1)

    # ================================================================ practice set (made up)
    fcats, fvals = EX_FOOD
    assert sum(fvals) == 40 and fvals[1] == 12 and 100 * fvals[0] / 40 == 35
    fig["ex_food"] = svg(560, 320, columns(0, 0, 560, 320, fcats, fvals,
                                           "Favorite game-day food of 40 students",
                                           "Number of students", "Food"),
                         "Column chart. " + ", ".join(f"{c} {v}" for c, v in zip(fcats, fvals)) + ".")
    ledges, lcounts = EX_LISTEN
    assert sum(lcounts) == 30 and lcounts[0] + lcounts[1] == 7 and sum(lcounts[:2]) < 15 <= sum(lcounts[:3])
    assert sum(lcounts[4:]) == 7
    fig["ex_listen"] = svg(640, 320, histogram(0, 0, 640, 320, ledges, lcounts,
                                               "Minutes of music per day, 30 students", "Minutes",
                                               "Number of students"),
                           "Histogram in bins 30 minutes wide. " + bins_sentence(ledges, lcounts, "minutes") + ".")
    x = EX_FOLLOW
    assert (x["b"] - x["start"]) / (x["a"] - x["start"]) == 2 and 100 * (x["b"] - x["a"]) / x["a"] == 5
    assert (96 - 12) / 7 == 12

    # numbers quoted in the chapter's quiz and mistakes, checked here
    assert (1300 - 1200) / (1250 - 1200) == 2 and 100 * (1300 - 1250) / 1250 == 4       # check yourself
    assert math.ceil(math.sqrt(36)) == 6 and (74 - 20) / 6 == 9                         # check yourself
    assert make_bins([3, 5, 8, 10, 10, 12, 14, 15, 19], 5, 0)[1] == [1, 2, 4, 2]         # check yourself
    assert (105 - 100) / (101 - 100) == 5 and round(100 * (105 - 101) / 101) == 4        # spot the mistake

    out["fig"] = fig
    return out
