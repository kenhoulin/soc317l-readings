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
            "se3": f(t["se"], 3), "z": f(t["z"]), "absz": f(abs(t["z"])), "tail": f(t["tail"], 3), "tailpct": pct(t["tail"]),
            "p": pval(t["p"]), "p4": pval(t["p"], 4), "ppct": pct(t["p"]), "gap": f(t["m"] - mu0), "gapabs": f(abs(t["m"] - mu0)),
            "gapmin": f(abs(t["m"] - mu0) * 60, 0), "se_min": f(60 * t["se"], 1)}


def fig_ruler(t):
    W, H = 720, 320
    d = NormalDist(8, t["se"])
    p = Panel(50, 690, 40, 220, 8 - 3.6 * t["se"], 8 + 3.6 * t["se"], d.pdf(8) * 1.08)
    p.curve(d)
    ticks = [8 + k * t["se"] for k in range(-3, 4)]
    p.axis(ticks, None, lambda x: f"{x:.2f}")
    for k, x in zip(range(-3, 4), ticks):
        p.out.append(text(p.sx(x), 276, f(k, 0), 13, weight=700, fill=PLUM))
    p.out += [text(W / 2, 258, "hours of sleep (above), standard errors from 8 (below)", 12, fill=MUTED),
              line(p.sx(8), 40, p.sx(8), p.yb, INK, 2, "6 4"), text(p.sx(8), 28, "the null hypothesis: 8 hours", 14, weight=700),
              line(p.sx(t["m"]), 120, p.sx(t["m"]), p.yb, ORANGE, 4),
              f'<circle cx="{p.sx(t["m"]):.1f}" cy="120" r="7" fill="{ORANGE}"/>',
              text(p.sx(t["m"]) - 12, 110, f"our sample mean: {t['m']:.2f}", 14, "end", 700, ORANGE),
              text(W / 2, 306, f"The sample mean sits {abs(t['z']):.2f} standard errors below 8.", 15, weight=700)]
    return doc(W, H, p.out, "Sampling distribution centered at 8 hours with the sample mean marked")


def fig_tails(t):
    W, H = 760, 300
    out = []
    z = abs(t["z"])
    for i, (name, areas, lab) in enumerate((("One-tailed: less than 8", 1, t["tail"]), ("Two-tailed: different from 8", 2, t["p"]))):
        x0 = 25 + i * 375
        p = Panel(x0, x0 + 335, 60, 210, -3.6, 3.6, 0.43)
        p.shade(N01, -3.6, -z, ORANGE, 0.75)
        if areas == 2:
            p.shade(N01, z, 3.6, ORANGE, 0.75)
        p.curve(N01)
        p.axis([-3, -2, -1, 0, 1, 2, 3], "z", lambda q: f(q, 0))
        p.out += [text(x0 + 168, 26, name, 15, weight=700), text(p.sx(-2.45), p.sy(0.13), f"{100 * t['tail']:.1f}%", 15, weight=700)]
        if areas == 2:
            p.out.append(text(p.sx(2.45), p.sy(0.13), f"{100 * t['tail']:.1f}%", 15, weight=700))
        p.out.append(text(x0 + 168, 280, f"p = {lab:.3f}", 17, weight=700, fill=ORANGE))
        out += p.out
    return doc(W, H, out, "One-tailed and two-tailed p-values for the same z")


def variables(data):
    s = data["sleep"]
    wk, we, av, gp = (col(s, k) for k in ("WeekdaySleep", "WeekendSleep", "AverageSleep", "GPA"))
    t, u, w = ztest(wk, 8), ztest(we, 8), ztest(av, 8)
    w7 = ztest(wk, 7)
    assert t["tail"] < 0.05 < t["p"] and 0.01 < u["p"] < 0.05 and w["p"] > 0.05 and abs(w7["z"]) > 10
    save("11-ruler.svg", fig_ruler(t))
    save("11-tails.svg", fig_tails(t))
    # typed: the gym example, 100 visits, mean 64, SD 20, claim 60; and with n = 25 and n = 400
    assert 20 / math.sqrt(100) == 2 and (64 - 60) / 2 == 2 and f"{2 * N01.cdf(-2):.4f}" == "0.0455" and f"{N01.cdf(-2):.4f}" == "0.0228"
    assert 4 / (20 / 5) == 1 and f"{2 * N01.cdf(-1):.2f}" == "0.32" and 4 / (20 / 20) == 4 and 2 * N01.cdf(-4) < 0.001
    assert f"{2 * N01.cdf(-1.96):.3f}" == "0.050" and f"{2 * N01.cdf(-2.58):.3f}" == "0.010"
    cols, last = data["sleep_columns"], len(s) + 1
    c, e = letter(cols, "WeekdaySleep"), letter(cols, "WeekendSleep")
    r = f"{c}2:{c}{last}"
    return {"week": pack(t, 8), "wkend": pack(u, 8), "avg": pack(w, 8), "seven": pack(w7, 7),
            "col": c, "cole": e, "last": str(last), "upper": f(1 - N01.cdf(t["z"]), 3),
            "x": {"mean": f"=AVERAGE({r})", "sd": f"=STDEV.S({r})", "n": f"=COUNT({r})", "ztest": f"=Z.TEST({r},8)",
                  "two": f"=2*MIN(Z.TEST({r},8),1-Z.TEST({r},8))"}}


def _check_practice():
    """Typed answers in exercises/11-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import sqrt
    from statistics import NormalDist
    p2 = lambda z: 2 * NormalDist().cdf(-abs(z))
    assert 9 / sqrt(144) == 0.75 and round(p2(2), 4) == 0.0455 and round(p2(2.4), 3) == 0.016
    assert abs(1.2 / (8 / sqrt(400)) - 3) < 1e-9


_check_practice()
