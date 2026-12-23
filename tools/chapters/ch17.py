"""Numbers and figures for chapters/17-regression-1.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403

FX, FY = [0, 1, 2, 3, 4], [30, 40, 80, 60, 140]


def fig_friends():
    """Two lines through chapter 6's five friends, with the squared misses."""
    W, H = 720, 360
    out = []
    for k, (a, b, title) in enumerate(((70, 0, "A flat line at the mean: 7,600"), (22, 24, "The best line: 1,840"))):
        x0 = 66 + k * 350
        p = Plot(x0, x0 + 280, 50, 290, -0.6, 5, 0, 160)
        p.axes(range(0, 6), range(0, 161, 40), "Nights out last week", "Dollars spent" if k == 0 else None, yf=lambda t: f"${t}")
        for x, y in zip(FX, FY):
            m = abs(p.sy(y) - p.sy(a + b * x))
            p.out.append(rect(p.sx(x) - (m if x == 4 else 0), min(p.sy(y), p.sy(a + b * x)), m, m, ORANGE, 0.22, ORANGE))
        p.seg(-0.4, a - 0.4 * b, 4.9, a + 4.9 * b, GREEN if k else INK, 3)
        for x, y in zip(FX, FY):
            p.dot(x, y, 6, BLUE, 1)
        p.out.append(text(x0 + 140, 32, title, 16, "middle", 700))
        out += p.out
    return doc(W, H, out, "Squared misses of two lines through the five friends")


def fig_deaths(yr, d, o):
    W, H = 720, 420
    p = Plot(72, 690, 24, 350, 2009.3, 2025.7, 0, 125)
    p.axes(range(2010, 2026, 3), range(0, 121, 20), "Year", "People killed in crashes", size=14)
    a, b = o["b"]
    p.seg(2009.5, a + b * -0.5, 2025.5, a + b * 15.5, GREEN, 3.5)
    for x, y in zip(yr, d):
        p.seg(x, y, x, a + b * (x - 2010), ORANGE, 2, "4 3")
    for x, y in zip(yr, d):
        p.dot(x, y, 6, BLUE, 1)
    i = yr.index(2015)
    p.out += [halo(p.sx(2015) - 12, p.sy(d[i]) - 6, f"2015: {d[i]:.0f}", 14, "end"), text(p.sx(2015) + 10, p.sy(89), f"residual {o['res'][i]:.1f}", 14, "start", 700, "#8a3d00"),
              halo(p.sx(2018.9), p.sy(76), "the regression line", 14, "start", 700, GREEN)]
    return doc(W, H, p.out, "Traffic deaths in Austin, 2010 to 2025, with a regression line")


def variables(data):
    y = data["years"]
    yr, d, c = col(y, "Year"), col(y, "Deaths"), col(y, "Crashes")
    assert yr == [float(v) for v in range(2010, 2026)]
    x = [v - 2010 for v in yr]
    o, r = ols(d, x), corr(x, d)
    raw = ols(d, yr)
    a, b = o["b"]
    assert abs(o["p"][1] - r["p"]) < 1e-12 and o["p"][1] < 0.001 and abs(o["r2"] - r["r"] ** 2) < 1e-12 and abs(raw["b"][1] - b) < 1e-9
    assert abs(b - r["r"] * sd(d) / sd(x)) < 1e-9 and abs(a - (mean(d) - b * mean(x))) < 1e-9
    big = max(range(16), key=lambda i: abs(o["res"][i]))
    assert yr[big] == 2015 and d[big] == 101 and d[big + 1] == 78 and a + b * -19 < 0 < a + b * -18  # 1991
    cd = corr(c, d)
    assert cd["p"] > 0.5 and c[-1] < c[0] and d[-1] > 1.9 * d[0]
    # "the count rose until 2019", "from about 60 to about 108", and deaths per 1,000 recorded crashes
    per10, per25 = 1000 * d[0] / c[0], 1000 * d[-1] / c[-1]
    assert yr[c.index(max(c))] == 2019 and f(a, 0) == "60" and f(a + 15 * b, 0) == "108" and per25 > 1.5 * per10
    # Census Bureau, city of Austin: 2010 census and July 1, 2025 estimate (data/sources-17-*.md)
    p10, p25 = 790390, 1002632
    r10, r25 = 1e5 * d[0] / p10, 1e5 * d[-1] / p25
    assert r25 / r10 > 1.5 and p25 / p10 < 1.3
    swap = ols(x, d)
    assert abs(swap["b"][1] * b - r["r"] ** 2) < 1e-9
    save("17-friends.svg", fig_friends())
    save("17-deaths.svg", fig_deaths(yr, d, o))
    # typed: the five friends
    fr, fc = ols(FY, FX), corr(FX, FY)
    assert abs(fr["b"][0] - 22) < 1e-9 and abs(fr["b"][1] - 24) < 1e-9 and abs(fr["sst"] - 7600) < 1e-6 and abs(fr["sse"] - 1840) < 1e-6
    assert f"{fr['r2']:.2f}" == "0.76" and f"{sd(FX):.2f}" == "1.58" and f"{sd(FY):.2f}" == "43.59" and f"{fc['r'] * sd(FY) / sd(FX):.1f}" == "24.0"
    assert [round(e) for e in fr["res"]] == [8, -6, 10, -34, 22] and sum(e * e for e in (8, 6, 10, 34, 22)) == 1840 and f"{0.8706 * 43.59 / 1.5811:.1f}" == "24.0"
    assert 22 + 24 * 3 == 94 and 22 + 24 * 2.5 == 82 and 1840 / 7600 < 0.25 and 22 + 24 * 7 == 190 and 22 + 24 * 30 == 742
    sse = lambda p, q: sum((v - p - q * u) ** 2 for u, v in zip(FX, FY))
    assert sse(70, 0) == 7600 and sse(22, 24) == 1840 and sse(30, 20) == 2000
    # typed: rent example: 500 + 1.4 per square foot
    assert abs(500 + 1.4 * 600 - 1340) < 1e-9
    cols = data["years_columns"]
    yc, dc, cc = letter(cols, "Year"), letter(cols, "Deaths"), letter(cols, "Crashes")
    new = letter(cols + ["SinceY"], "SinceY")
    X, Y = f"{new}2:{new}17", f"{dc}2:{dc}17"
    sq = lambda v: f"{v:,.0f}"
    # keys like y2015: Quarto cannot look up a key that is only digits
    pick = {f"y{int(v)}": {"d": f(d[i], 0), "fit": f(o["fit"][i], 1), "res": ("+" if o["res"][i] > 0 else "") + f(o["res"][i], 1)} for i, v in enumerate(yr)}
    return {"a": f(a), "b": f(b), "a3": f(a, 3), "b3": f(b, 3), "seb": f(o["se"][1], 3), "t": f(o["t"][1]), "df": str(o["df"]), "p": pval(o["p"][1]), "r": f(r["r"]), "r3": f(r["r"], 3), "r2": f(o["r2"]), "r2p": pct(o["r2"], 0), "rest": pct(1 - o["r2"], 0), "big": f(o["res"][big], 1),
            "s": f(o["s"], 1), "n": "16", "xm": f(mean(x), 1), "ym": f(mean(d), 2), "sx": f(sd(x)), "sy": f(sd(d)), "sst": sq(o["sst"]), "sse": sq(o["sse"]),
            "y": pick, "next": f(a + b * 16, 2), "next0": f(a + b * 16, 0), "y1991": f(a - 19 * b, 1), "y2050": f(a + 40 * b, 0), "ten": f(10 * b, 0), "rawa": f"{raw['b'][0]:,.0f}".replace("-", MINUS), "swap": f(swap["b"][1], 3),
            "min": f(min(d), 0), "max": f(max(d), 0), "crash": {"r": f(cd["r"]), "p": pval(cd["p"]), "first": sq(c[0]), "last": sq(c[-1]), "peak": sq(max(c)), "per10": f(per10, 1), "per20": f(1000 * d[10] / c[10], 1), "per25": f(per25, 1)},
            "pop": {"p10": f"{p10:,}", "p25": f"{p25:,}", "r10": f(r10, 1), "r25": f(r25, 1), "grow": f(100 * (p25 / p10 - 1), 0), "dgrow": f(100 * (d[-1] / d[0] - 1), 0), "linegrow": f(100 * (15 * b / a), 0), "line10": f(a, 0), "line25": f(a + 15 * b, 0), "rgrow": f(100 * (r25 / r10 - 1), 0)},
            "friends": {"r": f(fc["r"]), "sx": f(sd(FX)), "sy": f(sd(FY)), "r2": f(fr["r2"]), "r2p": pct(fr["r2"], 0), "rest": pct(1 - fr["r2"], 0)},
            "ycol": yc, "dcol": dc, "ccol": cc, "new": new,
            "x": {"slope": f"=SLOPE({Y},{X})", "int": f"=INTERCEPT({Y},{X})", "rsq": f"=RSQ({Y},{X})", "corr": f"=CORREL({Y},{X})", "fc": f"=FORECAST.LINEAR(16,{Y},{X})", "swap": f"=SLOPE({X},{Y})", "since": f"={yc}2-2010"}}


def _check_practice():
    """Typed answers in exercises/17-*.qmd (hand-worked examples, not dataset numbers)."""
    # Q1 to Q8: savings = 40 + 1.5 * hours worked last month; r = 0.8, sx = 20, sy = 37.5
    assert 0.8 * 37.5 / 20 == 1.5 and 100 - 1.5 * 40 == 40 and 40 + 1.5 * 60 == 130 and 142 - 130 == 12 and round(0.8 ** 2, 2) == 0.64
    # Q9: t = 0.9 / 0.3
    assert abs(0.9 / 0.3 - 3) < 1e-9 and round(t2(3, 28), 3) == 0.006
    f_ = ols([10, 14, 21, 25], [1, 2, 3, 4])
    assert round(f_["b"][1], 2) == 5.2 and round(f_["b"][0], 2) == 4.5


_check_practice()
