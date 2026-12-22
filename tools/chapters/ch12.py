"""Numbers and figures for chapters/12-confidence-intervals.qmd and its practice set. Summaries only.
In the coverage figure the 253 weeknight answers play the part of a whole population."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

Z = {"90": 1.645, "95": 1.96, "99": 2.576}
SEED = 319


def ci(v, level="95"):
    n, m, s = len(v), mean(v), sd(v)
    se = s / math.sqrt(n)
    moe = Z[level] * se
    return {"n": n, "m": m, "s": s, "se": se, "moe": moe, "lo": m - moe, "hi": m + moe}


def pack(c):
    return {"n": str(c["n"]), "mean": f(c["m"]), "s": f(c["s"]), "se": f(c["se"], 3), "moe": f(c["moe"]), "moe3": f(c["moe"], 3),
            "lo": f(c["lo"]), "hi": f(c["hi"]), "moe_min": f(60 * c["moe"], 0), "width": f(c["hi"] - c["lo"])}


def fig_coverage(v):
    mu = mean(v)
    rng = random.Random(SEED)
    rows = [ci(rng.choices(v, k=50)) for _ in range(20)]
    miss = sum(not (c["lo"] <= mu <= c["hi"]) for c in rows)
    W, H = 720, 470
    p = Panel(50, 690, 60, 400, 7, 8.8, 1)
    for i, c in enumerate(rows):
        y = 72 + i * 16.6
        hit = c["lo"] <= mu <= c["hi"]
        k = BLUE if hit else ORANGE
        p.out.append(line(p.sx(c["lo"]), y, p.sx(c["hi"]), y, k, 3 if hit else 5))
        p.out.append(f'<circle cx="{p.sx(c["m"]):.1f}" cy="{y:.1f}" r="5" fill="{k}"/>')
        if not hit:
            left = c["m"] < mu
            p.out.append(text(p.sx(c["lo"] if left else c["hi"]) + (-8 if left else 8), y + 5, "missed", 14, "end" if left else "start", 700, ORANGE))
    p.out.append(line(p.sx(mu), 48, p.sx(mu), 400, INK, 2.5, "6 4"))
    p.out.append(text(p.sx(mu), 36, f"the true mean: {mu:.2f} hours", 15, weight=700))
    p.axis([7, 7.2, 7.4, 7.6, 7.8, 8, 8.2, 8.4, 8.6, 8.8], "Hours of weeknight sleep", lambda t: f"{t:.1f}")
    # long-run coverage of the same recipe
    r2 = random.Random(SEED + 1)
    k = 10000
    hits = sum((lambda c: c["lo"] <= mu <= c["hi"])(ci(r2.choices(v, k=50))) for _ in range(k))
    return doc(W, H, p.out, "Twenty 95 percent confidence intervals from twenty samples"), miss, hits / k, mu


def fig_two(a, b):
    W, H = 720, 230
    p = Panel(190, 690, 40, 165, 7.6, 8.5, 1)
    p.axis([7.6, 7.8, 8, 8.2, 8.4], "Hours of sleep", lambda t: f"{t:.1f}")
    p.out.append(line(p.sx(8), 34, p.sx(8), 165, INK, 2.5, "6 4"))
    p.out.append(text(p.sx(8), 24, "8 hours", 14, weight=700))
    for y, c, name, k in ((75, a, "Weeknights", BLUE), (130, b, "Weekend nights", ORANGE)):
        p.out += [line(p.sx(c["lo"]), y, p.sx(c["hi"]), y, k, 5), line(p.sx(c["lo"]), y - 9, p.sx(c["lo"]), y + 9, k, 4),
                  line(p.sx(c["hi"]), y - 9, p.sx(c["hi"]), y + 9, k, 4),
                  f'<circle cx="{p.sx(c["m"]):.1f}" cy="{y}" r="8" fill="{k}"/>', text(175, y + 5, name, 15, "end", 700),
                  text(p.sx(c["m"]), y - 15, f"{c['lo']:.2f} to {c['hi']:.2f}", 14, weight=700)]
    return doc(W, H, p.out, "95 percent confidence intervals for weeknight and weekend sleep, with a line at 8 hours")


def variables(data):
    s = data["sleep"]
    wk, we, gp, dr = (col(s, k) for k in ("WeekdaySleep", "WeekendSleep", "GPA", "Drinks"))
    a, b = ci(wk), ci(we)
    assert a["lo"] < 8 < a["hi"] and b["lo"] > 8
    svg, miss, cover, mu = fig_coverage(wk)
    save("12-coverage.svg", svg)
    save("12-two.svg", fig_two(a, b))
    # typed: 100 renters, mean 1,150, SD 300; the poll of 1,065 with 52 percent
    assert 300 / 10 == 30 and f"{1.96 * 30:.1f}" == "58.8" and f"{1.645 * 30:.2f}" == "49.35" and f"{2.576 * 30:.2f}" == "77.28"
    se = math.sqrt(0.52 * 0.48 / 1065)
    assert f"{se:.4f}" == "0.0153" and f"{100 * 1.96 * se:.1f}" == "3.0"
    assert f"{1.96 * 300 / 20:.1f}" == "29.4"
    # American Community Survey 2024 1-year, table B19013, city of Austin (see data/sources-12-*.md)
    est, m90 = 90430, 2569
    acs_se = round(m90 / 1.645)
    m95 = round(1.96 * acs_se)
    k = lambda x: f"{x:,.0f}"
    acs = {"est": k(est), "moe90": k(m90), "lo90": k(est - m90), "hi90": k(est + m90), "se": k(acs_se),
           "moe95": k(m95), "lo95": k(est - m95), "hi95": k(est + m95)}
    assert round(100 * m90 / est) == 3
    assert f"{NormalDist().inv_cdf(0.525) * 30:.2f}" == "1.88"
    assert 100 * 1.96 * math.sqrt(0.81 * 0.19 / 40000) < 0.5 and 100 * 1.96 * 0.5 / math.sqrt(2e6) < 0.1
    cols, last = data["sleep_columns"], len(s) + 1
    c = letter(cols, "WeekdaySleep")
    e = letter(cols, "WeekendSleep")
    r = f"{c}2:{c}{last}"
    return {"range": {"min": f"{min(wk):.1f}", "max": f"{max(wk):.1f}"}, "acs": acs, "week": pack(a), "week90": pack(ci(wk, "90")), "week99": pack(ci(wk, "99")), "wkend": pack(b), "gpa": pack(ci(gp)),
            "drinks": pack(ci(dr)), "cover": {"miss": str(miss), "hit": str(20 - miss), "pct": pct(cover), "mu": f(mu)},
            "col": c, "cole": e,
            "x": {"mean": f"=AVERAGE({r})", "moe": f"=CONFIDENCE.NORM(0.05,STDEV.S({r}),COUNT({r}))",
                  "hand": f"=1.96*STDEV.S({r})/SQRT(COUNT({r}))"}}


def _check_practice():
    """Typed answers in exercises/12-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import sqrt
    from statistics import NormalDist
    assert round(1.96 * 6, 2) == 11.76 and round(2.576 * 6, 2) == 15.46
    assert round(1.96 * sqrt(0.24 / 400), 3) == 0.048
    assert round(NormalDist().inv_cdf(0.525) * 6, 2) == 0.38


_check_practice()
