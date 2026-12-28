"""Numbers and figures for chapters/11-z-test.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403


def ztest(v, mu0):
    n, m, s = len(v), mean(v), sd(v)
    se = s / math.sqrt(n)
    z = (m - mu0) / se
    tail = N01.cdf(-abs(z))
    return {"n": n, "m": m, "s": s, "se": se, "z": z, "tail": tail, "p": 2 * tail}


def pack(t, mu0):
    return {"n": str(t["n"]), "mean": f(t["m"]), "s": f(t["s"]), "root": f(math.sqrt(t["n"])), "se": f(t["se"], 4),
            "se3": f(t["se"], 3), "z": f(t["z"]), "absz": f(abs(t["z"])), "tail": f(t["tail"], 3), "tail4": f(t["tail"], 4),
            "tailpct": pct(t["tail"]), "tailpct2": pct(t["tail"], 2),
            "p": pval(t["p"]), "p4": pval(t["p"], 4), "ppct": pct(t["p"]), "gap": f(t["m"] - mu0), "gapabs": f(abs(t["m"] - mu0))}


def fig_ruler(t):
    W, H = 720, 320
    d = NormalDist(90, t["se"])
    p = Panel(50, 690, 40, 220, 90 - 3.6 * t["se"], 90 + 3.6 * t["se"], d.pdf(90) * 1.08)
    p.curve(d)
    ticks = [90 + k * t["se"] for k in range(-3, 4)]
    p.axis(ticks, None, lambda x: f"{x:.2f}")
    for k, x in zip(range(-3, 4), ticks):
        p.out.append(text(p.sx(x), 276, f(k, 0), 13, weight=700, fill=PLUM))
    p.out += [text(W / 2, 258, "mean inspection score in points (above), standard errors from 90 (below)", 12, fill=MUTED),
              line(p.sx(90), 40, p.sx(90), p.yb, INK, 2, "6 4"), text(p.sx(90), 28, "the null hypothesis: 90 points", 14, weight=700),
              line(p.sx(t["m"]), 120, p.sx(t["m"]), p.yb, ORANGE, 4),
              f'<circle cx="{p.sx(t["m"]):.1f}" cy="120" r="7" fill="{ORANGE}"/>',
              text(p.sx(t["m"]) - 12, 110, f"our sample mean: {t['m']:.2f}", 14, "end", 700, ORANGE),
              text(W / 2, 306, f"The sample mean sits {abs(t['z']):.2f} standard errors below 90.", 15, weight=700)]
    return doc(W, H, p.out, "Sampling distribution centered at 90 points with the sample mean marked")


def fig_tails(t):
    # panels stacked, so both fit on a phone screen at once
    W, H = 400, 565
    out = []
    z = abs(t["z"])
    for i, (name, areas, lab) in enumerate((("One-tailed: less than 90", 1, f(t["tail"], 3)), ("Two-tailed: different from 90", 2, f(t["p"], 3)))):
        y0 = i * 285
        p = Panel(30, 370, y0 + 60, y0 + 210, -3.6, 3.6, 0.43)
        p.shade(N01, -3.6, -z, ORANGE, 0.75)
        if areas == 2:
            p.shade(N01, z, 3.6, ORANGE, 0.75)
        p.curve(N01)
        p.axis([-3, -2, -1, 0, 1, 2, 3], "z", lambda q: f(q, 0))
        p.out += [text(200, y0 + 26, name, 16, weight=700), text(p.sx(-2.45), p.sy(0.13), f(t["tail"], 4), 15, weight=700)]
        if areas == 2:
            p.out.append(text(p.sx(2.45), p.sy(0.13), f(t["tail"], 4), 15, weight=700))
        p.out.append(text(200, y0 + 273, f"p = {lab}", 17, weight=700, fill=ORANGE))
        out += p.out
    return doc(W, H, out, "One-tailed and two-tailed p-values for the same z")


def zip_rows(rows, code):
    """Excel rows (first, last) and scores of one ZIP code; the file is sorted by ZIP."""
    idx = [i for i, r in enumerate(rows) if r["ZIP"] == code]
    assert idx == list(range(idx[0], idx[-1] + 1))
    return idx[0] + 2, idx[-1] + 2, [float(rows[i]["Score"]) for i in idx]


def variables(data):
    food = data["food"]
    (e1, e2, ev), (s1, s2, sv), (_, _, wv) = (zip_rows(food, z) for z in ("78702", "78704", "78705"))
    t, u, w = ztest(ev, 90), ztest(sv, 90), ztest(wv, 90)
    red = ztest(ev, 70)
    # claims made in words
    assert t["m"] < 90 and u["m"] < 90 and w["m"] > 90
    assert t["tail"] < 0.05 < t["p"] and u["p"] < 0.01 and w["p"] > 0.05 and red["z"] > 30
    assert ztest(ev, 89.5)["p"] > 0.05  # spot-the-mistake 5
    assert min(ev) < 70 and max(ev) == 100
    assert f(t["z"]) == f(-1.72) and f(t["tail"], 3) == "0.043" and f(t["p"], 3) == "0.085"
    assert f(u["z"]) == f(-2.60) and f(u["p"], 3) == "0.009" and f(w["z"]) == "1.07"
    # the printed doubling must reconcile: 2 x the four-decimal tail = the three-decimal p
    assert f(2 * float(f(t["tail"], 4)), 3) == pval(t["p"])
    assert f(2 * float(f(t["tail"], 4)), 3) == f(t["p"], 3)  # figure: two tails of 0.0425 make p = 0.085
    save("11-ruler.svg", fig_ruler(t))
    save("11-tails.svg", fig_tails(t))
    # typed: the gym example, 100 visits, mean 64, SD 20, claim 60; and with n = 25 and n = 400
    assert 20 / math.sqrt(100) == 2 and (64 - 60) / 2 == 2 and f"{2 * N01.cdf(-2):.3f}" == "0.046" and f"{N01.cdf(-2):.3f}" == "0.023"
    assert 4 / (20 / 5) == 1 and f"{2 * N01.cdf(-1):.2f}" == "0.32" and 4 / (20 / 20) == 4 and 2 * N01.cdf(-4) < 0.001
    assert f"{2 * N01.cdf(-1.96):.3f}" == "0.050" and f"{2 * N01.cdf(-2.58):.3f}" == "0.010"
    # typed: the widget's starting values and prompts (claim 90, n 250)
    wz = lambda m, s, n: (m - 90) / (s / math.sqrt(n))
    wp = lambda z: 2 * N01.cdf(-abs(z))
    assert f"{wz(89.1, 7.2, 250):.2f}" == "-1.98" and f"{wp(wz(89.1, 7.2, 250)):.3f}" == "0.048"
    assert f"{wz(89.1, 9.6, 250):.2f}" == "-1.48" and f"{wp(wz(89.4, 7.2, 500)):.3f}" == "0.062" and f"{wp(wz(89.4, 7.2, 600)):.3f}" == "0.041"
    assert N01.cdf(-wz(89.1, 7.2, 250)) > 0.97
    cols = data["food_columns"]
    c = letter(cols, "Score")
    r = f"{c}{e1}:{c}{e2}"
    step = float(f(t["m"] - 90).replace(MINUS, "-")) / float(f(t["se"], 3))
    # Section 5 uses the small file restaurants-two-zips.xlsx: 75 places drawn at random from each ZIP code.
    zs = data["zips"]
    (a1, a2, av), (b1, b2, bv) = (zip_rows(zs, z) for z in ("78702", "78704"))
    assert (a1, a2, b1, b2) == (2, 76, 77, 151) and len(zs) == 150 and letter(data["zips_columns"], "Score") == c
    ts, us = ztest(av, 90), ztest(bv, 90)
    # prose: both means are below 90, the standard errors are larger than with every place, and neither test rejects at 0.05
    assert ts["m"] < 90 and us["m"] < 90 and ts["se"] > t["se"] and us["se"] > u["se"] and ts["p"] > 0.05 and us["p"] > 0.05
    assert 1 - N01.cdf(ts["z"]) > 0.5                      # Z.TEST returns the big side
    assert abs(ts["m"] - t["m"]) < 0.5 and 0.8 < 90 - us["m"] < 1.3 and 0.8 < 90 - u["m"] < 1.3   # "nearly the same mean", "a gap of about a point"
    rs = f"{c}{a1}:{c}{a2}"
    small = {"east": pack(ts, 90), "south": pack(us, 90), "first": str(a1), "last": str(a2), "per": str(len(av)),
             "srange": f"{c}{b1}:{c}{b2}", "upper": f(1 - N01.cdf(ts["z"]), 3),
             "x": {"mean": f"=AVERAGE({rs})", "sd": f"=STDEV.S({rs})", "n": f"=COUNT({rs})", "ztest": f"=Z.TEST({rs},90)",
                   "two": f"=2*MIN(Z.TEST({rs},90),1-Z.TEST({rs},90))"}}
    return {"sm": small, "east": pack(t, 90), "south": pack(u, 90), "west": pack(w, 90), "red": pack(red, 70),
            "rounded": f(step), "col": c, "zipcol": letter(cols, "ZIP"), "first": str(e1), "last": str(e2),
            "sfirst": str(s1), "slast": str(s2), "range": r, "srange": f"{c}{s1}:{c}{s2}",
            "min": f(min(ev), 0), "max": f(max(ev), 0), "upper": f(1 - N01.cdf(t["z"]), 3),
            "allmean": f(mean(col(food, "Score"))),
            "x": {"mean": f"=AVERAGE({r})", "sd": f"=STDEV.S({r})", "n": f"=COUNT({r})", "ztest": f"=Z.TEST({r},90)",
                  "two": f"=2*MIN(Z.TEST({r},90),1-Z.TEST({r},90))"}}


def _check_practice():
    """Typed answers in exercises/11-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import sqrt
    from statistics import NormalDist
    p2 = lambda z: 2 * NormalDist().cdf(-abs(z))
    assert 9 / sqrt(144) == 0.75 and round(p2(2), 3) == 0.046 and round(p2(2.4), 3) == 0.016
    assert abs(1.2 / (8 / sqrt(400)) - 3) < 1e-9


_check_practice()
