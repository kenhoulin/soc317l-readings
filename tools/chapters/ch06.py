"""Numbers and figures for chapters/06-correlation-describing.qmd and its practice set.

variables(data) returns SUMMARIES ONLY (counts, means, standard deviations, correlations),
from the public datasets in data (see load_external in ../compute.py): the Austin neighborhood
data, the Music & Mental Health survey and the speed-dating file. No row is ever written to
_variables.yml. Figures: the teaching figures use made-up data from a fixed seed; real_figures plots
individual points from the neighborhood and Music & Mental Health files only (public, terms allow it).
Speed dating (no license) appears as summaries only, never as points.
The site uses no class data.

It also checks (with assert) every hand-worked teaching number typed in the chapter and the
practice set, and writes the chapter's figures to images/06-*.svg (only when they change).
Standard library only.
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
IMAGES = ROOT / "images"

MINUS = "−"
YOUNG_CUT = 50        # tracts where more than this percent of residents are 18 to 24


# ---------------------------------------------------------------- arithmetic

def mean(v):
    return sum(v) / len(v)


def parts(xs, ys):
    """Every piece of Pearson's r for paired lists."""
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    sp = sum(a * b for a, b in zip(dx, dy))
    ssx = sum(a * a for a in dx)
    ssy = sum(b * b for b in dy)
    sx, sy = math.sqrt(ssx / (n - 1)), math.sqrt(ssy / (n - 1))
    r = sp / math.sqrt(ssx * ssy)
    return {"n": n, "mx": mx, "my": my, "dx": dx, "dy": dy, "sp": sp, "ssx": ssx, "ssy": ssy,
            "sx": sx, "sy": sy, "cov": sp / (n - 1), "r": r}


def pearson(xs, ys):
    return parts(xs, ys)["r"]


def r2(r):
    """r to two decimals with a real minus sign; never '-0.00'."""
    s = f"{r:.2f}"
    if s in ("-0.00", "0.00"):
        return "0.00"
    return s.replace("-", MINUS)


def strength(r):
    """The course's rule of thumb (legacy deck 6, slide 20; lecture deck 6; Lab 4; section 2 of
    the chapter). It is applied to r ROUNDED to two decimals and ignores the sign:
    below 0.40 weak or none, 0.40 to 0.60 moderate, above 0.60 strong."""
    a = round(abs(r) + 1e-12, 2)
    if a < 0.40:
        return "weak or none"
    if a <= 0.60:
        return "moderate"
    return "strong"


def reading(r):
    """A phrase that fits after 'there is ...'."""
    s = strength(r)
    direction = "positive" if r > 0 else "negative"
    if s == "weak or none":
        if r2(r) == "0.00":
            return "a weak relationship, or none"
        return f"a weak {direction} relationship, or none"
    return f"a {s} {direction} relationship"


def near(a, b, tol=0.005):
    return abs(a - b) < tol


# ---------------------------------------------------------------- teaching lists (made up)

FRIENDS_X = [0, 1, 2, 3, 4]            # nights out last week
FRIENDS_Y = [30, 40, 80, 60, 140]      # dollars spent last week
SIXTH_OUTLIER = (1, 400)               # one night out, one very expensive night
SIXTH_ON_TREND = (5, 150)

CURVE_X = [0, 1, 2, 3, 4]              # cups of coffee
CURVE_Y = [2, 5, 6, 5, 2]              # focus, 0 to 10

PRACTICE_X = [1, 2, 3, 6]              # home football games
PRACTICE_Y = [2, 1, 4, 5]              # other UT sports events

LEGACY_X = [8, 4, 6, 15, 17, 1, 13]    # practice set, the Excel question
LEGACY_Y = [7, 18, 12, 4, 5, 20, 6]


def teaching_checks():
    """Assert every typed number in the chapter and practice set. Returns values for the page."""
    out = {}
    p = parts(FRIENDS_X, FRIENDS_Y)
    assert p["mx"] == 2 and p["my"] == 70
    assert p["dx"] == [-2, -1, 0, 1, 2] and p["dy"] == [-40, -30, 10, -10, 70]
    assert [a * b for a, b in zip(p["dx"], p["dy"])] == [80, 30, 0, -10, 140]
    assert p["sp"] == 240 and p["ssx"] == 10 and p["ssy"] == 7600 and p["cov"] == 60
    assert f"{p['sx']:.2f}" == "1.58" and f"{p['sy']:.2f}" == "43.59"
    assert f"{p['r']:.2f}" == "0.87"
    # the page divides 240 by 4 x 1.58 x 43.59 with ROUNDED standard deviations: same answer
    assert f"{4 * 1.58 * 43.59:.2f}" == "275.49" and f"{240 / 275.49:.2f}" == "0.87"
    assert f"{60 / (1.58 * 43.59):.2f}" == "0.87" and f"{1.58 * 43.59:.2f}" == "68.87"
    # standardized distances of the friend with 4 nights out and $140
    assert f"{2 / 1.58:.2f}" == "1.27" and f"{70 / 43.59:.2f}" == "1.61"
    # the lecture's version of the formula
    n = 5
    sx_, sy_ = sum(FRIENDS_X), sum(FRIENDS_Y)
    sxx = sum(x * x for x in FRIENDS_X)
    syy = sum(y * y for y in FRIENDS_Y)
    sxy = sum(x * y for x, y in zip(FRIENDS_X, FRIENDS_Y))
    assert (sx_, sy_, sxx, syy, sxy) == (10, 350, 30, 32100, 940)
    top = n * sxy - sx_ * sy_
    under = (n * sxx - sx_ ** 2) * (n * syy - sy_ ** 2)
    assert top == 1200 and (n * sxx - sx_ ** 2) == 50 and (n * syy - sy_ ** 2) == 38000
    assert under == 1900000 and f"{math.sqrt(under):.2f}" == "1378.40"
    assert f"{top / math.sqrt(under):.2f}" == "0.87"
    # units: dollars to cents, and swapping x with y, change nothing
    cents = [100 * y for y in FRIENDS_Y]
    pc = parts(FRIENDS_X, cents)
    assert pc["cov"] == 6000 and f"{pc['sy']:.0f}" == "4359" and near(pc["r"], p["r"], 1e-12)
    assert near(pearson(FRIENDS_Y, FRIENDS_X), p["r"], 1e-12)
    assert near(pearson(FRIENDS_X, [y + 25 for y in FRIENDS_Y]), p["r"], 1e-12)
    out["friends_r"] = r2(p["r"])

    # a sixth friend far from the pattern, and one on the pattern
    r_out = pearson(FRIENDS_X + [SIXTH_OUTLIER[0]], FRIENDS_Y + [SIXTH_OUTLIER[1]])
    r_on = pearson(FRIENDS_X + [SIXTH_ON_TREND[0]], FRIENDS_Y + [SIXTH_ON_TREND[1]])
    out["sixth_out_r"] = r2(r_out)
    out["sixth_on_r"] = r2(r_on)
    out["sixth_out_reading"] = reading(r_out)
    assert strength(r_out) == "weak or none" and r_on > p["r"]
    # strength words typed in the chapter and the practice set for made-up values
    assert strength(p["r"]) == "strong" and strength(0.60) == "moderate" and strength(0.61) == "strong"
    assert strength(0.40) == "moderate" and strength(0.39) == "weak or none"
    assert strength(-0.75) == "strong" and strength(-0.82) == "strong" and strength(0.35) == "weak or none"
    assert strength(0.30) == "weak or none" and strength(0.791) == "strong" and strength(-0.92) == "strong"
    assert strength(0.85) == "strong" and strength(0.45) == "moderate"

    # where the sixth friend turns r negative (the slider grid): only 0, 1 or 7 nights
    grid = {(x, y): pearson(FRIENDS_X + [x], FRIENDS_Y + [y]) for x in range(8) for y in range(0, 401, 10)}
    neg = [(x, y) for (x, y), r in grid.items() if round(r, 2) < 0]
    assert all((x == 0 and y >= 220) or (x == 1 and y >= 360) or (x == 7 and y <= 10) for x, y in neg)
    out["r_min"] = r2(min(grid.values()))

    # the curve: a perfect pattern with r exactly 0
    pc2 = parts(CURVE_X, CURVE_Y)
    assert pc2["mx"] == 2 and pc2["my"] == 4 and pc2["sp"] == 0
    assert [a * b for a, b in zip(pc2["dx"], pc2["dy"])] == [4, -1, 0, 1, -4]

    # spot the mistake / check yourself
    assert near(pearson([1, 2, 3], [10, 8, 6]), -1, 1e-12)
    assert near(pearson([1, 2, 3], [2, 4, 6]), 1, 1e-12)
    q = parts([1, 2, 3], [1, 3, 2])                    # check yourself: r = 0.5
    assert q["sp"] == 1 and q["ssx"] == 2 and q["ssy"] == 2 and near(q["r"], 0.5, 1e-12)
    q = parts([0, 2, 4], [9, 5, 4])                    # check yourself: sum of products
    assert q["mx"] == 2 and q["my"] == 6 and q["sp"] == -10
    assert f"{q['r']:.2f}" == "-0.94"
    assert f"{12 / (2 * 2.0 * 4.0):.2f}" == "0.75"     # check yourself: 12 / ((n-1) sx sy), n = 3

    # practice set
    q = parts(PRACTICE_X, PRACTICE_Y)
    assert q["mx"] == 3 and q["my"] == 3
    assert q["dx"] == [-2, -1, 0, 3] and q["dy"] == [-1, -2, 1, 2]
    assert q["sp"] == 10 and q["ssx"] == 14 and q["ssy"] == 10
    assert f"{q['sx']:.2f}" == "2.16" and f"{q['sy']:.2f}" == "1.83"
    assert f"{q['cov']:.2f}" == "3.33" and f"{q['r']:.2f}" == "0.85"
    assert f"{10 / (3 * 2.16 * 1.83):.2f}" == "0.84"   # with rounded SDs: 0.84, noted in the answer
    lg = parts(LEGACY_X, LEGACY_Y)
    assert f"{lg['r']:.2f}" == "-0.92"
    assert near(pearson([1, 2, 3, 4], [5, 5, 5, 6]), pearson([10, 20, 30, 40], [5, 5, 5, 6]), 1e-12)
    return out


# ---------------------------------------------------------------- public data (summaries only)

def pairs(rows, a, b):
    xs, ys = [], []
    for r in rows:
        if r[a].strip() != "" and r[b].strip() != "":
            xs.append(float(r[a]))
            ys.append(float(r[b]))
    return xs, ys


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, rem = divmod(i - 1, 26)
        s = chr(65 + rem) + s
    return s


MAIN_X, MAIN_Y = "MedianIncome", "SurfaceTempF"


def real_numbers(data):
    hoods, mxmh, dating = data["hoods"], data["mxmh"], data["dating"]
    out = {}
    xs, ys = pairs(hoods, MAIN_X, MAIN_Y)
    p = parts(xs, ys)
    main = {
        "n": str(p["n"]),
        "n_minus_1": str(p["n"] - 1),
        "n_blank": str(len(hoods) - p["n"]),
        "mean_x": f"{p['mx']:,.0f}",
        "mean_y": f"{p['my']:.1f}",
        "sd_x": f"{p['sx']:,.0f}",
        "sd_y": f"{p['sy']:.2f}",
        "sp": f"{p['sp']:,.0f}".replace("-", MINUS),
        "bottom": f"{(p['n'] - 1) * p['sx'] * p['sy']:,.0f}",
        "r": r2(p["r"]),
        "reading": reading(p["r"]),
    }
    # the prose says: a moderate negative relationship
    assert p["r"] < 0 and strength(p["r"]) == "moderate", "section 4 prose: moderate negative"

    # Mean temperature in three income groups of census tracts.
    groups = [lambda x: x < 75000, lambda x: 75000 <= x < 125000, lambda x: x >= 125000]
    means = []
    for i, test in enumerate(groups, start=1):
        g = [y for x, y in zip(xs, ys) if test(x)]
        assert len(g) >= 5, "each income group needs 5 or more tracts"
        means.append(mean(g))
        main[f"g{i}"] = {"n": str(len(g)), "mean": f"{mean(g):.1f}"}
    assert means[0] > means[1] > means[2], "section 4 prose: mean temperature falls as income rises"
    out["main"] = main

    # The pairs table in section 4: (key, rows, x, y, expected strength)
    spec = [("diploma_unins", hoods, "NoDiplomaPct", "UninsuredPct", "strong"),
            ("income_unins", hoods, "MedianIncome", "UninsuredPct", "moderate"),
            ("young_poverty", hoods, "Age18to24Pct", "PovertyPct", "moderate"),
            ("pop_temp", hoods, "Population", "SurfaceTempF", "weak or none"),
            ("female_temp", hoods, "FemalePct", "SurfaceTempF", "weak or none"),
            ("hours_anx", mxmh, "Hours per day", "Anxiety", "weak or none")]
    for key, rows, a, b, want in spec:
        xa, yb = pairs(rows, a, b)
        r = pearson(xa, yb)
        assert strength(r) == want, f"{key}: prose says {want}, got r = {r:.3f}"
        out[key] = {"n": f"{len(xa):,}", "r": r2(r), "reading": reading(r)}
    assert pearson(*pairs(hoods, "NoDiplomaPct", "UninsuredPct")) > 0
    assert pearson(*pairs(hoods, "MedianIncome", "UninsuredPct")) < 0
    assert pearson(*pairs(hoods, "Age18to24Pct", "PovertyPct")) > 0
    assert abs(pearson(*pairs(hoods, "Population", "SurfaceTempF"))) < 0.05
    assert abs(pearson(*pairs(hoods, "FemalePct", "SurfaceTempF"))) < 0.10

    # The far-out student tracts: r with and without the tracts that are mostly 18 to 24.
    young = [r for r in hoods if float(r["Age18to24Pct"]) > YOUNG_CUT]
    rest = [r for r in hoods if float(r["Age18to24Pct"]) <= YOUNG_CUT]
    r_rest = pearson(*pairs(rest, "Age18to24Pct", "PovertyPct"))
    assert 3 <= len(young) <= 10 and all(float(r["PovertyPct"]) > 50 for r in young)
    assert strength(r_rest) == "weak or none" and r_rest > 0
    out["young"] = {"n": str(len(young)), "n_rest": str(len(rest)), "cut": str(YOUNG_CUT), "r_rest": r2(r_rest)}

    # Speed dating: summaries only, across date rows (the same person appears in many rows).
    ax, lk = pairs(dating, "attr", "like")
    pd_ = parts(ax, lk)
    assert strength(pd_["r"]) == "strong"
    bins = [("4 or below", lambda v: v <= 4), ("above 4 to 6", lambda v: 4 < v <= 6),
            ("above 6 to 8", lambda v: 6 < v <= 8), ("above 8", lambda v: v > 8)]
    d = {"n": f"{pd_['n']:,}", "r": r2(pd_["r"]), "reading": reading(pd_["r"]),
         "strength": strength(pd_["r"]), "mean_attr": f"{pd_['mx']:.2f}", "mean_like": f"{pd_['my']:.2f}",
         "sd_attr": f"{pd_['sx']:.2f}", "sd_like": f"{pd_['sy']:.2f}"}
    prev = 0
    for i, (label, test) in enumerate(bins, start=1):
        g = [y for x, y in zip(ax, lk) if test(x)]
        assert len(g) >= 5 and mean(g) > prev, "speed dating: mean liking rises with attractiveness"
        prev = mean(g)
        d[f"b{i}"] = {"label": label, "n": f"{len(g):,}", "mean": f"{mean(g):.2f}"}
    out["dating"] = d

    # Excel (section 5): the real column letters of the two variables in neighborhoods.xlsx. CORREL skips a pair
    # when either cell is empty, the same pairwise rule as pairs() above.
    last = len(hoods) + 1
    header = data["hoods_columns"]
    lx, ly = col_letter(header.index(MAIN_X)), col_letter(header.index(MAIN_Y))
    bx, cy = f"${lx}$2:${lx}${last}", f"${ly}$2:${ly}${last}"
    out["col_x"], out["col_y"] = lx, ly
    f = {
        "correl": f"=CORREL({bx},{cy})",
        "count": f"=COUNT({bx})",
        "sd_x": f"=STDEV.S({bx})",
        "sd_y": f"=STDEV.S({cy})",
        "range_x": f"{lx}1:{lx}{last}",
        "range_y": f"{ly}1:{ly}{last}",
    }
    out["last_row"] = str(last)
    # Section 5: STDEV.S of temperature over every neighborhood, not only those with an income.
    temps = [float(r[MAIN_Y]) for r in hoods if r[MAIN_Y].strip() != ""]
    sd_all = f"{parts(temps, temps)['sx']:.2f}"
    assert len(temps) == len(hoods) and sd_all != main["sd_y"]
    out["sd_y_all"] = sd_all
    out["formula_html"] = {k: v.replace("$", "&#36;") for k, v in f.items()}

    # Section 5 uses the small file neighborhoods-small.xlsx (150 rows at most), a random sample of the tracts.
    hs, hd = data["hoods_s"], data["hoods_s_columns"]
    assert len(hs) <= 150 and (col_letter(hd.index(MAIN_X)), col_letter(hd.index(MAIN_Y))) == (lx, ly)
    sl = len(hs) + 1
    sb, sc = f"{lx}2:{lx}{sl}", f"{ly}2:{ly}{sl}"     # no dollar signs: these formulas are typed once and never filled
    sp = parts(*pairs(hs, MAIN_X, MAIN_Y))
    main_r = p["r"]
    st_all = [float(r[MAIN_Y]) for r in hs]
    sd_s_all = f"{parts(st_all, st_all)['sx']:.2f}"
    # prose: some neighborhoods have no income, r has the sign and rough size of Section 4's, and the two SDs differ
    assert sp["n"] < len(hs) and sp["r"] * main_r > 0 and abs(sp["r"] - main_r) < 0.15 and sd_s_all != f"{sp['sy']:.2f}"
    assert strength(sp["r"]) == strength(main_r) == "moderate" and sp["r"] < 0   # prose: the same reading, moderate and negative
    blanks = [i + 2 for i, r in enumerate(hs) if not r[MAIN_X].strip()]
    assert len(blanks) == 2 and all(r[MAIN_Y].strip() for r in hs)
    out["sm"] = {"blank_cells": f"{lx}{blanks[0]} and {lx}{blanks[1]}", "sd_x": f"{sp['sx']:,.2f}",
                 "n": str(len(hs)), "last_row": str(sl), "r": r2(sp["r"]), "n_pairs": str(sp["n"]), "n_blank": str(len(hs) - sp["n"]),
                 "sd_y": f"{sp['sy']:.2f}", "sd_y_all": sd_s_all,
                 "formula_html": {k: v.replace("$", "&#36;") for k, v in {
                     "correl": f"=CORREL({sb},{sc})", "count": f"=COUNT({sb})", "sd_x": f"=STDEV.S({sb})", "sd_y": f"=STDEV.S({sc})",
                     "range_x": f"{lx}1:{lx}{sl}", "range_y": f"{ly}1:{ly}{sl}", "both": f"{lx}1:{lx}{sl},{ly}1:{ly}{sl}"}.items()}}
    return out


# ---------------------------------------------------------------- figures (made-up data only)

INK = "#1f2933"
DOT = "#1f6f8b"
ACCENT = "#8a1c4f"
GRID = "#c9d1d8"
POS = "#1b6e3a"
NEG = "#8a3d00"
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif\""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=14, anchor="middle", weight=400, fill=INK, rotate=None):
    rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}"{rot}>{esc(s)}</text>')


def exact_r(n, r, rng):
    """n made-up points whose correlation is exactly r (both lists standardized)."""
    def standardize(v):
        m = mean(v)
        v = [a - m for a in v]
        s = math.sqrt(sum(a * a for a in v) / len(v))
        return [a / s for a in v]
    def draw():                       # a bell-shaped draw with no extreme values
        while True:
            v = rng.gauss(0, 1)
            if abs(v) < 1.9:
                return v
    z1 = standardize([draw() for _ in range(n)])
    z2 = [draw() for _ in range(n)]
    m2 = mean(z2)
    z2 = [a - m2 for a in z2]
    b = sum(a * c for a, c in zip(z2, z1)) / sum(c * c for c in z1)
    z2 = standardize([a - b * c for a, c in zip(z2, z1)])
    y = [r * a + math.sqrt(1 - r * r) * c for a, c in zip(z1, z2)]
    assert near(pearson(z1, y), r, 1e-9)
    return z1, y


class Panel:
    """One scatterplot inside a larger SVG."""

    def __init__(self, x, y, w, h, xr, yr, left=58, bottom=46, top=34, right=14):
        self.x0, self.x1 = x + left, x + w - right
        self.y0, self.y1 = y + h - bottom, y + top      # y0 is the bottom edge
        self.cx = (self.x0 + self.x1) / 2
        self.top = y
        self.xr, self.yr = xr, yr
        self.out = []

    def sx(self, v):
        return self.x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.x1 - self.x0)

    def sy(self, v):
        return self.y0 - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * (self.y0 - self.y1)

    def frame(self, xlabel, ylabel, title=None, xticks=None, yticks=None, yfmt=str, xfmt=str):
        o = self.out
        o.append(f'<line x1="{self.x0:.1f}" y1="{self.y0:.1f}" x2="{self.x1:.1f}" y2="{self.y0:.1f}" stroke="{INK}" stroke-width="2"/>')
        o.append(f'<line x1="{self.x0:.1f}" y1="{self.y0:.1f}" x2="{self.x0:.1f}" y2="{self.y1:.1f}" stroke="{INK}" stroke-width="2"/>')
        for t in xticks or []:
            o.append(f'<line x1="{self.sx(t):.1f}" y1="{self.y0:.1f}" x2="{self.sx(t):.1f}" y2="{self.y0 + 5:.1f}" stroke="{INK}"/>')
            o.append(text(self.sx(t), self.y0 + 19, xfmt(t), 13))
        for t in yticks or []:
            o.append(f'<line x1="{self.x0 - 5:.1f}" y1="{self.sy(t):.1f}" x2="{self.x0:.1f}" y2="{self.sy(t):.1f}" stroke="{INK}"/>')
            o.append(text(self.x0 - 8, self.sy(t) + 4.5, yfmt(t), 13, "end"))
        o.append(text(self.cx, self.y0 + (38 if xticks else 22), xlabel, 14))
        o.append(text(self.x0 - (44 if yticks else 14), (self.y0 + self.y1) / 2, ylabel, 14, rotate=-90))
        if title:
            o.append(text(self.cx, self.top + 20, title, 15, weight=700))

    def dots(self, xs, ys, r=5.5, fill=DOT, opacity=None):
        op = f' fill-opacity="{opacity}"' if opacity else ""
        sw = "0.6" if opacity else "1.2"
        for a, b in zip(xs, ys):
            self.out.append(f'<circle cx="{self.sx(a):.1f}" cy="{self.sy(b):.1f}" r="{r}" fill="{fill}"{op} stroke="#ffffff" stroke-width="{sw}"/>')

    def diamond(self, a, b, s=9, fill=ACCENT):
        cx, cy = self.sx(a), self.sy(b)
        self.out.append(f'<polygon points="{cx:.1f},{cy - s:.1f} {cx + s:.1f},{cy:.1f} {cx:.1f},{cy + s:.1f} {cx - s:.1f},{cy:.1f}" '
                        f'fill="{fill}" stroke="#ffffff" stroke-width="1.5"/>')

    def svg(self):
        return "\n".join(self.out)


def svg_doc(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" {FONT}>\n'
            f'<title>{esc(title)}</title>\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>\n')


def dollars(t):
    return f"${t}"


def fig_friends():
    p = Panel(0, 0, 640, 330, (-0.5, 4.5), (0, 160), left=78, bottom=58, top=40)
    p.frame("Nights out last week", "Dollars spent last week", "Five friends, one dot each",
            xticks=[0, 1, 2, 3, 4], yticks=[0, 40, 80, 120, 160], yfmt=dollars)
    p.dots(FRIENDS_X, FRIENDS_Y, r=8)
    for a, b in zip(FRIENDS_X, FRIENDS_Y):
        p.out.append(text(p.sx(a) + 13, p.sy(b) + 5, f"${b}", 14, "start"))
    return svg_doc(640, 330, p.svg(), "Scatterplot of five friends: nights out and dollars spent last week")


def fig_strength():
    rng = random.Random(62)
    rs = [0.2, 0.5, 0.9, -0.2, -0.5, -0.9]
    body = []
    for i, r in enumerate(rs):
        xs, ys = exact_r(40, r, rng)
        col, row = i % 3, i // 3
        lim = max(abs(v) for v in xs + ys) + 0.35
        p = Panel(col * 250 + 4, row * 262, 250, 262, (-lim, lim), (-lim, lim), left=16, bottom=14, top=38, right=14)
        p.frame("", "", f"r = {r2(r)} ({strength(r)})")
        p.dots(xs, ys, r=4)
        body.append(p.svg())
    return svg_doc(760, 528, "\n".join(body),
                   "Six scatterplots with correlations from weak to strong, positive and negative")


def fig_quadrants():
    p = Panel(0, 0, 640, 360, (-0.5, 4.5), (0, 160), left=78, bottom=58, top=40)
    mx, my = 2, 70
    o = p.out
    # shaded quarters: same side of both means (plus), opposite sides (minus)
    def rect(xa, xb, ya, yb, fill):
        o.append(f'<rect x="{p.sx(xa):.1f}" y="{p.sy(yb):.1f}" width="{p.sx(xb) - p.sx(xa):.1f}" '
                 f'height="{p.sy(ya) - p.sy(yb):.1f}" fill="{fill}"/>')
    rect(mx, 4.5, my, 160, "#e3f3e8")
    rect(-0.5, mx, 0, my, "#e3f3e8")
    rect(-0.5, mx, my, 160, "#fdf1e6")
    rect(mx, 4.5, 0, my, "#fdf1e6")
    p.frame("Nights out last week", "Dollars spent last week",
            "Which side of each mean is every friend on?",
            xticks=[0, 1, 2, 3, 4], yticks=[0, 40, 80, 120, 160], yfmt=dollars)
    o.append(f'<line x1="{p.sx(mx):.1f}" y1="{p.y0:.1f}" x2="{p.sx(mx):.1f}" y2="{p.y1:.1f}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
    o.append(f'<line x1="{p.x0:.1f}" y1="{p.sy(my):.1f}" x2="{p.x1:.1f}" y2="{p.sy(my):.1f}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
    o.append(text(p.sx(mx) + 6, p.y1 + 14, "mean: 2 nights", 13, "start", 700))
    o.append(text(p.x1 - 4, p.sy(my) - 7, "mean: $70", 13, "end", 700))
    o.append(text(p.sx(3.6), p.sy(150), "above, above: +", 14, "middle", 700, POS))
    o.append(text(p.sx(0.5), p.sy(8), "below, below: +", 14, "middle", 700, POS))
    o.append(text(p.sx(0.5), p.sy(150), "below, above: −", 14, "middle", 700, NEG))
    o.append(text(p.sx(3.6), p.sy(8), "above, below: −", 14, "middle", 700, NEG))
    p.dots(FRIENDS_X, FRIENDS_Y, r=8)
    prods = ["+80", "+30", "0", "−10", "+140"]
    for a, b, lab in zip(FRIENDS_X, FRIENDS_Y, prods):
        anchor, dx = ("end", -13) if a == 4 else ("start", 13)
        o.append(text(p.sx(a) + dx, p.sy(b) + (-12 if a == 2 else 5), lab, 14, anchor, 700))
    return svg_doc(640, 360, p.svg(),
                   "The five friends with the two means drawn as dashed lines and each product labelled")


def trap_data():
    rng = random.Random(63)
    z1, z2 = exact_r(12, 0.0, rng)
    xs = [3 + 0.8 * a for a in z1]
    ys = [4 + 1.0 * b for b in z2]
    return xs, ys, (9, 13)


def fig_traps():
    body = []
    p = Panel(4, 0, 372, 340, (-0.5, 4.5), (0, 8), left=62, bottom=58, top=40)
    p.frame("Cups of coffee", "Focus (0 to 10)", "A curve: r = " + r2(pearson(CURVE_X, CURVE_Y)),
            xticks=[0, 1, 2, 3, 4], yticks=[0, 2, 4, 6, 8])
    p.dots(CURVE_X, CURVE_Y, r=8)
    body.append(p.svg())
    xs, ys, (ox, oy) = trap_data()
    r_with = pearson(xs + [ox], ys + [oy])
    q = Panel(384, 0, 372, 340, (0, 10), (0, 15), left=62, bottom=58, top=40)
    q.frame("Home games attended", "Burnt-orange shirts owned", "One outlier: r = " + r2(r_with),
            xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 5, 10, 15])
    q.dots(xs, ys, r=6)
    q.diamond(ox, oy)
    q.out.append(text(q.sx(ox) - 14, q.sy(oy) + 5, "one superfan", 13, "end", 700, ACCENT))
    body.append(q.svg())
    return svg_doc(760, 340, "\n".join(body),
                   "Two scatterplots: a curved pattern with r of zero, and a cloud with one outlier")


def k_fmt(t):
    return f"${t // 1000}k" if t else "$0"


def real_panel(x, y, w, h, data_xy, xr, yr, xticks, yticks, xl, yl, title, xfmt=str, dot=3.6, left=58, bottom=52):
    xs, ys = data_xy
    assert all(xr[0] <= a <= xr[1] for a in xs) and all(yr[0] <= b <= yr[1] for b in ys), title
    p = Panel(x, y, w, h, xr, yr, left=left, bottom=bottom, top=36, right=12)
    p.frame(xl, yl, title, xticks=xticks, yticks=yticks, xfmt=xfmt)
    p.dots(xs, ys, r=dot, opacity=0.45)
    return p


def real_figures(data):
    """Scatterplots of the PUBLIC neighborhood and Music & Mental Health files. (Not speed dating.)"""
    hoods, mxmh = data["hoods"], data["mxmh"]
    figs = {}
    main = pairs(hoods, MAIN_X, MAIN_Y)
    pm = parts(*main)
    p = real_panel(0, 0, 640, 380, main, (0, 260000), (107, 127), [0, 50000, 100000, 150000, 200000, 250000],
                   [110, 115, 120, 125], "Median household income of the neighborhood",
                   "Summer surface temperature (°F)",
                   f"Income and surface temperature, {pm['n']} neighborhoods: r = {r2(pm['r'])}", xfmt=k_fmt, dot=4.5,
                   left=62, bottom=58)
    o = p.out
    o.append(f'<line x1="{p.sx(pm["mx"]):.1f}" y1="{p.y0:.1f}" x2="{p.sx(pm["mx"]):.1f}" y2="{p.y1:.1f}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4"/>')
    o.append(f'<line x1="{p.x0:.1f}" y1="{p.sy(pm["my"]):.1f}" x2="{p.x1:.1f}" y2="{p.sy(pm["my"]):.1f}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4"/>')
    o.append(text(p.sx(pm["mx"]) + 6, p.y1 + 14, f"mean income ${pm['mx']:,.0f}", 13, "start", 700, ACCENT))
    o.append(text(p.x1 - 4, p.sy(pm["my"]) - 7, f"mean {pm['my']:.1f} °F", 13, "end", 700, ACCENT))
    figs["06-main-scatter.svg"] = svg_doc(640, 380, p.svg(), f"Scatterplot of median household income and summer surface temperature for {pm['n']} neighborhoods")

    def one(a, b, rows=hoods):
        xs, ys = pairs(rows, a, b)
        return (xs, ys), pearson(xs, ys), len(xs)
    specs = [("NoDiplomaPct", "UninsuredPct", "Positive", "No diploma (%)", "Uninsured (%)", (-2, 63), (-2, 63), [0, 30, 60], [0, 30, 60], str),
             (MAIN_X, MAIN_Y, "Negative", "Median income", "Surface temp. (°F)", (0, 260000), (107, 127), [50000, 150000, 250000], [110, 115, 120, 125], k_fmt),
             ("FemalePct", "SurfaceTempF", "Near zero", "Female (%)", "Surface temp. (°F)", None, (107, 127), None, [110, 115, 120, 125], str)]
    body = []
    for i, (a, b, name, xl, yl, xr, yr, xt, yt, xf) in enumerate(specs):
        xy, r, n = one(a, b)
        if xr is None:
            lo, hi = int(min(xy[0]) // 10 * 10), int(-(-max(xy[0]) // 10) * 10)
            xr, xt = (lo, hi), list(range(lo, hi + 1, 20))
        body.append(real_panel(i * 250 + 4, 0, 250, 270, xy, xr, yr, xt, yt, xl, yl, f"{name}: r = {r2(r)}", xf).svg())
    figs["06-direction.svg"] = svg_doc(760, 270, "\n".join(body), "Three scatterplots of Austin neighborhoods: a positive, a negative and a near-zero relationship")

    specs = [(hoods, MAIN_X, "UninsuredPct", "Median income", "Uninsured (%)", (0, 260000), (-2, 60), [50000, 150000, 250000], [0, 30, 60], k_fmt),
             (hoods, "Age18to24Pct", "PovertyPct", "Aged 18 to 24 (%)", "Below poverty (%)", (-3, 100), (-3, 95), [0, 50, 100], [0, 40, 80], str),
             (mxmh, "Hours per day", "Anxiety", "Hours of music per day", "Anxiety (0 to 10)", (-1, 25), (-0.5, 10.5), [0, 6, 12, 18, 24], [0, 5, 10], str)]
    body = []
    for i, (rows, a, b, xl, yl, xr, yr, xt, yt, xf) in enumerate(specs):
        xy, r, n = one(a, b, rows)
        title = f"r = {r2(r)}" +("" if rows is hoods else " (survey)")
        body.append(real_panel(i * 250 + 4, 0, 250, 270, xy, xr, yr, xt, yt, xl, yl, title, xf).svg())
    figs["06-pairs.svg"] = svg_doc(760, 270, "\n".join(body), "Three scatterplots of real pairs: income and uninsured, young residents and poverty, music hours and anxiety")
    return figs


def fig_dating(d):
    """Bar chart of mean liking in the four partner-attractiveness groups (summaries only)."""
    MUTED = "#4a5560"
    W, H = 600, 320
    x0, x1, y0, y1 = 70, 580, 270, 50           # plot box: y0 is the baseline (0), y1 the top (10)
    sy = lambda v: y0 - (y0 - y1) * v / 10
    body = [text(W / 2, 26, "Mean liking by the partner's attractiveness rating", 16, "middle", 700)]
    for t in range(0, 11, 2):
        body.append(f'<line x1="{x0}" y1="{sy(t):.1f}" x2="{x1}" y2="{sy(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        body.append(text(x0 - 8, sy(t) + 4, str(t), 12, "end", 400, MUTED))
    body.append(text(18, (y0 + y1) / 2, "Mean liking (1 to 10)", 13, "middle", 400, INK, rotate=-90))
    slot = (x1 - x0) / 4
    bw = 70
    for i in range(1, 5):
        g = d[f"b{i}"]
        m = float(g["mean"])
        cx = x0 + slot * (i - 0.5)
        body.append(f'<rect x="{cx - bw / 2:.1f}" y="{sy(m):.1f}" width="{bw}" height="{y0 - sy(m):.1f}" fill="{DOT}"/>')
        body.append(text(cx, sy(m) - 6, f"{m:.2f}", 13, "middle", 700))
        body.append(text(cx, y0 + 20, g["label"], 13))
        body.append(text(cx, y0 + 37, f"{g['n']} dates", 12, "middle", 400, MUTED))
    return svg_doc(W, H, "\n".join(body), "Bar chart of mean liking in four groups of partner attractiveness ratings")


def write_figures(data, dating):
    IMAGES.mkdir(exist_ok=True)
    figs = {"06-friends-scatter.svg": fig_friends(),
            "06-strength.svg": fig_strength(), "06-quadrants.svg": fig_quadrants(),
            "06-traps.svg": fig_traps(), "06-dating-groups.svg": fig_dating(dating)}
    figs.update(real_figures(data))
    for name, svg in figs.items():
        path = IMAGES / name
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- entry point

def variables(data):
    out = {"t": teaching_checks()}
    xs, ys, (ox, oy) = trap_data()
    r_without, r_with = pearson(xs, ys), pearson(xs + [ox], ys + [oy])
    assert abs(r_without) < 0.005 and strength(r_with) == "strong"
    assert (ox, oy) == (9, 13) and r2(r_with) == "0.84"  # typed in practice question 11
    out["trap"] = {"n": str(len(xs)), "r_without": r2(r_without), "r_with": r2(r_with),
                   "reading_with": reading(r_with), "strength_with": strength(r_with)}
    out.update(real_numbers(data))
    write_figures(data, out["dating"])
    return out
