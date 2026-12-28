"""Numbers and figures for chapters/18-regression-2.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
from statistics import quantiles
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403


def thirds(v):
    """0, 1, 2 for the lowest, middle and highest third."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    g = [0] * len(v)
    for k, i in enumerate(order):
        g[i] = 3 * k // len(v)
    return g


def fig_two(T, L, I, one, two):
    W, H = 720, 400
    out = []
    g = thirds(I)
    looks = ((ORANGE, diamond, 5.5, "lowest third of incomes"), (MUTED, triangle, 5.5, "middle third"), (BLUE, circle, 4.5, "highest third of incomes"))
    for k in range(2):
        x0 = 62 + k * 350
        p = Plot(x0, x0 + 290, 48, 300, 108, 126, 68, 90)
        p.axes(range(110, 126, 5), range(70, 91, 5), "Surface temperature (°F)", "Life expectancy (years)" if k == 0 else None)
        for i in range(len(T)):
            c, s, r, _ = looks[g[i]]
            p.dot(T[i], L[i], r if k else 4.5, c if k else INK, 0.55 if k else 0.4, s if k else circle)
        if k == 0:
            p.seg(108, one["b"][0] + one["b"][1] * 108, 126, one["b"][0] + one["b"][1] * 126, INK, 3.5, "8 5")
        else:
            for j in range(3):
                t = [T[i] for i in range(len(T)) if g[i] == j]
                inc = mean([I[i] for i in range(len(T)) if g[i] == j])
                h = lambda x: two["b"][0] + two["b"][1] * x + two["b"][2] * inc
                # dotted, dashed, solid: the three lines are not told apart by color alone
                p.seg(min(t), h(min(t)), max(t), h(max(t)), "#8a3d00" if j == 0 else looks[j][0] if j == 2 else INK, 4, ("3 5", "12 6", None)[j])
        p.out.append(text(x0 + 145, 30, "Heat alone" if k == 0 else "Heat, with income held constant", 16, "middle", 700))
        out += p.out
    x = 90
    for c, s, r, name in looks:
        out += [s(x, 372, 7, c, 0.9), text(x + 14, 377, name, 14, "start")]
        x += 60 + 8.2 * len(name)
    return doc(W, H, out, "Heat and life expectancy in Austin neighborhoods, without and with income")


def fig_dummy(a, b):
    W, H = 720, 340
    p = Plot(90, 660, 24, 275, -0.45, 1.45, 6, 23)
    p.axes([0, 1], range(6, 23, 4), "Weekend (0 = no, 1 = yes)", "Average trip (minutes)", lambda t: str(t), size=14)
    m = (mean(a), mean(b))
    p.seg(-0.3, m[0] - 0.3 * (m[1] - m[0]), 1.3, m[1] + 0.3 * (m[1] - m[0]), GREEN, 3.5)
    for x, v, shape, c in ((0, a, circle, BLUE), (1, b, diamond, ORANGE)):
        for y, o in zip(v, fan(v, 251 / 17, 12)):
            p.out.append(shape(p.sx(x) + o, p.sy(y), 6, c, 0.7))
        p.seg(x - 0.12, m[x], x + 0.12, m[x], INK, 4)
    p.out += [halo(p.sx(0.17), p.sy(9.4), f"intercept {m[0]:.1f}, the weekday mean", 14, "start", 700),
              halo(p.sx(0.5), p.sy(mean(m)) - 46, f"slope: +{m[1] - m[0]:.1f} minutes", 15, "middle", 700, GREEN), halo(p.sx(1) + 100, p.sy(m[1]) + 40, f"weekend mean, {m[1]:.1f}", 14, "middle", 700)]
    return doc(W, H, p.out, "Regression with a 0/1 variable: the line passes through both group means")


def model(o, names, d=3):
    r = {}
    for k, name in enumerate(["a"] + names):
        r[name] = {"b": f(o["b"][k], d), "babs": f(abs(o["b"][k]), d), "b2": f(o["b"][k]), "b2abs": f(abs(o["b"][k])), "se": f(o["se"][k], d), "t": f(o["t"][k]), "p": pval(o["p"][k]),
                   "star": "***" if o["p"][k] < 0.001 else "**" if o["p"][k] < 0.01 else "*" if o["p"][k] < 0.05 else ""}
    r.update(r2=f(o["r2"], 3), r2p=pct(o["r2"], 0), adj=f(o["adj"], 3), n=str(o["n"]), df=str(o["df"]), F=f(o["F"]), pF=pval(o["pF"]))
    return r


def variables(data):
    h = data["health"]
    L, T, I, N = (col(h, k) for k in ("LifeExpectancy", "SurfaceTempF", "Income10K", "NoDiplomaPct"))
    assert len(h) == len(L) == len(T) == len(I) == len(N) == 214
    m1, mi, m2, m3 = ols(L, T), ols(L, I), ols(L, T, I), ols(L, T, I, N)
    ti = corr(T, I)
    assert m1["p"][1] < 0.001 and m2["p"][1] > 0.4 and m2["p"][2] < 0.001 and ti["r"] < -0.4 and m3["p"][1] > 0.3 and m3["p"][2] < 0.01 and m3["p"][3] < 0.001
    assert m1["r2"] < m2["r2"] < m3["r2"] and abs(m2["b"][1]) < abs(m1["b"][1]) / 4
    g = thirds(I)
    cool = [mean([T[i] for i in range(214) if g[i] == j]) for j in range(3)]
    assert cool[0] > cool[1] > cool[2]
    save("18-two.svg", fig_two(T, L, I, m1, m2))
    s = data["daysample"]
    wk, we = (col(s, "MeanMinutes", lambda r, d=d: r["DayType"] == d) for d in ("Weekday", "Weekend"))
    dm, tt = ols(col(s, "MeanMinutes"), col(s, "Weekend")), t_two(wk, we)
    assert abs(dm["p"][1] - tt["p"]) < 1e-12 and abs(dm["b"][0] - tt["m1"]) < 1e-9 and abs(dm["b"][1] + tt["gap"]) < 1e-9 and abs(dm["t"][1] + tt["t"]) < 1e-9
    save("18-dummy.svg", fig_dummy(wk, we))
    ex = m2["b"][0] + m2["b"][1] * 117 + m2["b"][2] * 8
    # "the arithmetic as printed gives the same answer"
    assert f(float(f(m2["b"][0]).replace(",", "")) - 0.043 * 117 + 0.279 * 8, 1) == f(ex, 1) and f(abs(m2["b"][1]), 3) == "0.043" and f(m2["b"][2], 3) == "0.279"
    # heat alone within each third of incomes: only the richest third has a significant slope
    third = [ols([L[i] for i in range(len(T)) if g[i] == k], [T[i] for i in range(len(T)) if g[i] == k]) for k in range(3)]
    assert third[0]["p"][1] > 0.5 and third[1]["p"][1] > 0.5 and third[2]["b"][1] < 0 and third[2]["p"][1] < 0.05
    # section 4: with income also held constant, the richest third's heat slope could be luck
    rich = [i for i in range(len(T)) if g[i] == 2]
    assert ols([L[i] for i in rich], [T[i] for i in rich], [I[i] for i in rich])["p"][1] > 0.05
    # section 3: a change across the middle half of the neighborhoods (Excel QUARTILE.INC)
    iqr = {k: q3 - q1 for k, (q1, _, q3) in (("t", quantiles(T, n=4, method="inclusive")), ("i", quantiles(I, n=4, method="inclusive")))}
    # typed (spot the mistake 5): n = 50, R squared from .171 with 2 predictors to .173 with 3
    adj = lambda r2, k: 1 - (1 - r2) * 49 / (49 - k)
    assert f(adj(.171, 2), 3) == "0.136" and f(adj(.173, 3), 3) == "0.119"
    # typed: rent = 600 + 1.2 per square foot - 40 per mile, and + 150 with parking
    assert abs(600 + 1.2 * 500 - 40 * 3 - 1080) < 1e-9 and abs(600 + 1.2 * 500 - 40 * 3 + 150 - 1230) < 1e-9 and abs(600 + 1.2 * 500 - 40 * 5 - 1000) < 1e-9
    # typed: reading the output: 0.30 / 0.10
    assert abs(0.3 / 0.1 - 3) < 1e-9 and f"{t2(3, 97):.3f}" == "0.003" and f"{t2(1.5, 97):.3f}" == "0.137"
    # Berkeley 1973 (Bickel et al.): 44 and 35 percent of 8,442 and 4,321
    assert 44 - 35 == 9
    # typed: Celsius to Fahrenheit, a difference of 2.6 degrees
    assert f"{2.6 * 1.8:.1f}" == "4.7"
    c = data["health_columns"]
    q = {k: letter(c, k) for k in c}
    Y = f"{q['LifeExpectancy']}1:{q['LifeExpectancy']}215"
    X = f"{q['SurfaceTempF']}1:{q['Income10K']}215"
    assert ord(q["Income10K"]) - ord(q["SurfaceTempF"]) == 1 and ord(q["NoDiplomaPct"]) - ord(q["Income10K"]) == 1
    dc = data["daysample_columns"]
    res = {"m1": model(m1, ["t"]), "mi": model(mi, ["i"]), "m2": model(m2, ["t", "i"]), "m3": model(m3, ["t", "i", "nd"]), "dm": model(dm, ["w"]),
            "ti": f(ti["r"]), "n": "214", "ten1": f(10 * abs(m1["b"][1]), 1), "ten2": f(10 * abs(m2["b"][1]), 1), "ex": f(ex, 1), "perdollar": f(m2["b"][2] / 10000, 6), "lmean": f(mean(L), 1), "lmin": f(min(L), 1), "lmax": f(max(L), 1),
            "tmin": f(min(T), 0), "tmax": f(max(T), 0), "hot": {"lo": f(cool[0], 1), "hi": f(cool[2], 1), "llo": f(mean([L[i] for i in range(214) if g[i] == 0]), 1), "lhi": f(mean([L[i] for i in range(214) if g[i] == 2]), 1)},
            "iqr": {"t": f(iqr["t"], 1), "i": f"{10000 * iqr['i']:,.0f}", "tyears": f(abs(m2["b"][1]) * iqr["t"], 1), "iyears": f(m2["b"][2] * iqr["i"], 1)},
            "shrink": f(100 * (1 - m2["b"][1] / m1["b"][1]), 0),
            "x": {"y": Y, "x": X, "x1": f"{q['SurfaceTempF']}1:{q['SurfaceTempF']}215", "x3": f"{q['SurfaceTempF']}1:{q['NoDiplomaPct']}215",
                  "linest": f"=LINEST({Y.replace('1:', '2:', 1)},{X.replace('1:', '2:', 1)},TRUE,TRUE)", "dy": f"{letter(dc, 'MeanMinutes')}1:{letter(dc, 'MeanMinutes')}41", "dx": f"{letter(dc, 'Weekend')}1:{letter(dc, 'Weekend')}41"}}
    # Section 5 uses the small file neighborhood-health-small.xlsx (150 rows at most), a random sample of the tracts.
    hs = data["health_s"]
    assert len(hs) <= 150 and data["health_s_columns"] == c
    sL, sT, sI, sN = (col(hs, k) for k in ("LifeExpectancy", "SurfaceTempF", "Income10K", "NoDiplomaPct"))
    s1, s2 = ols(sL, sT), ols(sL, sT, sI)
    # prose: the same story as Section 4: heat matters alone, and not once income is held constant
    assert s1["p"][1] < 0.05 and s2["p"][1] > 0.05 and s2["p"][2] < 0.001 and s2["p"][0] < 0.001
    last = len(hs) + 1
    sY, sX = f"{q['LifeExpectancy']}1:{q['LifeExpectancy']}{last}", f"{q['SurfaceTempF']}1:{q['Income10K']}{last}"
    s3 = ols(sL, sT, sI, sN)
    assert s1["r2"] < s2["r2"] < s3["r2"]
    sm = {"r2_1": f(s1["r2"], 3), "r2_3": f(s3["r2"], 3), "n": str(len(hs)), "m2": model(s2, ["t", "i"]), "m1p": pval(s1["p"][1]),
          "x": {"y": sY, "x": sX, "x1": f"{q['SurfaceTempF']}1:{q['SurfaceTempF']}{last}", "x3": f"{q['SurfaceTempF']}1:{q['NoDiplomaPct']}{last}",
                "linest": f"=LINEST({sY.replace('1:', '2:', 1)},{sX.replace('1:', '2:', 1)},TRUE,TRUE)"}}
    sm["m2"]["a"]["pexcel"], sm["m2"]["i"]["pexcel"], sm["m2"]["i"]["pplain"] = sci(s2["p"][0], 3), sci(s2["p"][2], 3), f(s2["p"][2], 9)
    res["sm"] = sm
    res["m2"]["t"]["prep"] = f"{m2['p'][1]:.3f}".lstrip("0")          # quoted report sentence
    res["m2"]["a"]["pexcel"] = sci(m2["p"][0], 3)
    res["m2"]["i"]["pexcel"] = sci(m2["p"][2], 3)
    res["m2"]["i"]["pplain"] = f(m2["p"][2], 9)
    return res


def _check_practice():
    """Typed answers in exercises/18-*.qmd (hand-worked examples, not dataset numbers)."""
    # wage = 12 + 0.8 * years of school past 12 + 0.5 * years of experience - 3 * woman
    assert 12 + 0.8 * 4 + 0.5 * 10 == 20.2 and abs(12 + 0.8 * 4 + 0.5 * 10 - 3 - 17.2) < 1e-9
    assert round(0.8 / 0.2, 6) == 4 and round(0.5 / 0.4, 2) == 1.25 and t2(1.25, 196) > 0.05 and 200 - 3 - 1 == 196
    assert round(-3 / 1.2, 2) == -2.5 and round(t2(2.5, 196), 3) == 0.013


_check_practice()
