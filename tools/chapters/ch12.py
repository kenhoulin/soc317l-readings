"""Numbers and figures for chapters/12-confidence-intervals.qmd and its practice set. Summaries only.
In the coverage figure the scores of all places in the restaurant file play the part of a whole population."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

Z = {"90": 1.645, "95": 1.96, "99": 2.576}
SEED = 536


def ci(v, level="95"):
    n, m, s = len(v), mean(v), sd(v)
    se = s / math.sqrt(n)
    moe = Z[level] * se
    return {"n": n, "m": m, "s": s, "se": se, "moe": moe, "lo": m - moe, "hi": m + moe}


def pack(c):
    return {"n": str(c["n"]), "mean": f(c["m"]), "s": f(c["s"]), "se": f(c["se"], 3), "moe": f(c["moe"]),
            "lo": f(c["lo"]), "hi": f(c["hi"]), "width": f(c["hi"] - c["lo"])}


def fig_coverage(v):
    mu = mean(v)
    rng = random.Random(SEED)
    rows = [ci(rng.choices(v, k=50)) for _ in range(20)]
    miss = sum(not (c["lo"] <= mu <= c["hi"]) for c in rows)
    W, H = 720, 470
    p = Panel(50, 690, 60, 400, 86, 96, 1)
    for i, c in enumerate(rows):
        y = 72 + i * 16.6
        hit = c["lo"] <= mu <= c["hi"]
        k = BLUE if hit else ORANGE
        assert 86 <= c["lo"] and c["hi"] <= 96
        p.out.append(line(p.sx(c["lo"]), y, p.sx(c["hi"]), y, k, 3 if hit else 5))
        p.out.append(f'<circle cx="{p.sx(c["m"]):.1f}" cy="{y:.1f}" r="5" fill="{k}"/>')
        if not hit:
            left = c["m"] < mu
            p.out.append(text(p.sx(c["lo"] if left else c["hi"]) + (-8 if left else 8), y + 5, "missed", 14, "end" if left else "start", 700, ORANGE))
    p.out.append(line(p.sx(mu), 48, p.sx(mu), 400, INK, 2.5, "6 4"))
    p.out.append(text(p.sx(mu), 36, f"the true mean: {mu:.2f} points", 15, weight=700))
    p.axis(list(range(86, 97)), "Mean inspection score (points)", str)
    assert miss == 1 and all(c["hi"] < mu for c in rows if not (c["lo"] <= mu <= c["hi"]))  # alt text: one miss, left
    # long-run coverage of the same recipe
    r2 = random.Random(SEED + 1)
    k = 10000
    hits = sum((lambda c: c["lo"] <= mu <= c["hi"])(ci(r2.choices(v, k=50))) for _ in range(k))
    return doc(W, H, p.out, "Twenty 95 percent confidence intervals from twenty samples"), miss, hits / k, mu


def fig_two(a, b):
    W, H = 720, 230
    p = Panel(190, 690, 40, 165, 88, 90.5, 1)
    p.axis([88, 88.5, 89, 89.5, 90, 90.5], "Mean inspection score (points)", lambda t: f"{t:.1f}")
    p.out.append(line(p.sx(90), 34, p.sx(90), 165, INK, 2.5, "6 4"))
    p.out.append(text(p.sx(90), 24, "90 points", 14, weight=700))
    for y, c, name, k in ((75, a, "East Austin, 78702", BLUE), (130, b, "South Austin, 78704", ORANGE)):
        p.out += [line(p.sx(c["lo"]), y, p.sx(c["hi"]), y, k, 5), line(p.sx(c["lo"]), y - 9, p.sx(c["lo"]), y + 9, k, 4),
                  line(p.sx(c["hi"]), y - 9, p.sx(c["hi"]), y + 9, k, 4),
                  f'<circle cx="{p.sx(c["m"]):.1f}" cy="{y}" r="8" fill="{k}"/>', text(175, y + 5, name, 15, "end", 700),
                  text(p.sx(c["m"]), y - 15, f"{c['lo']:.2f} to {c['hi']:.2f}", 14, weight=700)]
    return doc(W, H, p.out, "95 percent confidence intervals for two ZIP codes' inspection scores, with a line at 90 points")


def two_p(c, mu0):
    return 2 * N01.cdf(-abs((c["m"] - mu0) / c["se"]))


def variables(data):
    food = data["food"]
    scores = col(food, "Score")
    idx = {z: [i for i, r in enumerate(food) if r["ZIP"] == z] for z in ("78702", "78704")}
    for v in idx.values():
        assert v == list(range(v[0], v[-1] + 1))  # sorted by ZIP: one block of rows
    ev, sv = ([float(food[i]["Score"]) for i in idx[z]] for z in ("78702", "78704"))
    trips = col(data["trips"], "Minutes")
    pop = data["trips_pop"]
    t, a, b = ci(trips), ci(ev), ci(sv)
    # claims made in words
    assert t["lo"] < pop["mean"] < t["hi"]
    assert a["lo"] < 90 < a["hi"] and b["hi"] < 90
    assert not ci(ev, "90")["lo"] < 90 < ci(ev, "90")["hi"] and ci(ev, "99")["lo"] < 90 < ci(ev, "99")["hi"]
    assert 0.05 < two_p(a, 90) < 0.10  # typed: "the 90 percent row of the table left 90 out: p ... is below 0.10"
    assert two_p(a, 90) > 0.05 > two_p(b, 90) and two_p(a, 89.5) > 0.05
    assert t["s"] > 10 and 0 < 90 - b["hi"] < 90 - b["lo"] < 2
    assert a["s"] > 7 and min(ev) < 70
    svg, miss, cover, mu = fig_coverage(scores)
    assert 0.93 < cover < 0.96
    save("12-coverage.svg", svg)
    save("12-two.svg", fig_two(a, b))
    # typed: 100 renters, mean 1,150, SD 300; the poll of 1,065 with 52 percent
    assert 300 / 10 == 30 and f"{1.96 * 30:.1f}" == "58.8" and f"{1.645 * 30:.2f}" == "49.35" and f"{2.576 * 30:.2f}" == "77.28"
    se = math.sqrt(0.52 * 0.48 / 1065)
    assert f"{se:.4f}" == "0.0153" and f"{100 * 1.96 * se:.1f}" == "3.0"
    assert f"{1.96 * 300 / 20:.1f}" == "29.4"
    # typed: the widget's prose (normal, SD 6, 95 percent): width about 5 minutes at n = 25, about 1 at n = 400
    assert round(2 * 1.96 * 6 / 5) == 5 and round(2 * 1.96 * 6 / 20) == 1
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
    cols = data["trips_columns"]
    c = letter(cols, "Minutes")
    r = f"{c}2:{c}{len(trips) + 1}"
    fc = letter(data["food_columns"], "Score")
    # Section 5 uses the small files bike-trips-small.xlsx and restaurants-two-zips.xlsx (150 rows at most).
    ts, zs = col(data["trips_s"], "Minutes"), data["zips"]
    assert len(ts) == len(data["trips_s"]) <= 150 and letter(data["trips_s_columns"], "Minutes") == c
    zi = {z: [i for i, q in enumerate(zs) if q["ZIP"] == z] for z in ("78702", "78704")}
    assert zi["78702"] == list(range(75)) and zi["78704"] == list(range(75, 150)) and letter(data["zips_columns"], "Score") == fc
    st_, sa, sb = ci(ts), ci([float(zs[i]["Score"]) for i in zi["78702"]]), ci([float(zs[i]["Score"]) for i in zi["78704"]])
    # prose: fewer trips, wider interval; it still holds the true mean; both ZIP code intervals now include 90
    assert st_["moe"] > t["moe"] and st_["lo"] < pop["mean"] < st_["hi"]
    assert sa["lo"] < 90 < sa["hi"] and sb["lo"] < 90 < sb["hi"] and sb["moe"] > b["moe"]
    sr = f"{c}2:{c}{len(ts) + 1}"
    small = {"trips": pack(st_), "east": pack(sa), "south": pack(sb), "erange": f"{fc}2:{fc}76", "srange": f"{fc}77:{fc}151",
             "x": {"mean": f"=AVERAGE({sr})", "sd": f"=STDEV.S({sr})", "n": f"=COUNT({sr})", "hand": f"=1.96*STDEV.S({sr})/SQRT(COUNT({sr}))"}}
    east = dict(pack(a), p=pval(two_p(a, 90)))
    south = dict(pack(b), p=pval(two_p(b, 90)), near=f(90 - b["hi"]), far=f(90 - b["lo"]), gap=f(90 - b["m"]))
    return {"sm": small, "acs": acs, "trips": dict(pack(t), min=f(min(trips), 1), max=f(max(trips), 1)),
            "pop": {"n": f"{pop['n']:,}", "mean": f(pop["mean"])},
            "east": east, "east90": pack(ci(ev, "90")), "east99": pack(ci(ev, "99")), "south": south,
            "cover": {"miss": str(miss), "hit": str(20 - miss), "pct": pct(cover), "mu": f(mu)},
            "col": c, "range": r,
            "erange": f"{fc}{idx['78702'][0] + 2}:{fc}{idx['78702'][-1] + 2}",
            "srange": f"{fc}{idx['78704'][0] + 2}:{fc}{idx['78704'][-1] + 2}",
            "x": {"mean": f"=AVERAGE({r})", "sd": f"=STDEV.S({r})", "n": f"=COUNT({r})",
                  "hand": f"=1.96*STDEV.S({r})/SQRT(COUNT({r}))"}}


def _check_practice():
    """Typed answers in exercises/12-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import sqrt
    from statistics import NormalDist
    assert round(1.96 * 6, 2) == 11.76 and round(2.576 * 6, 2) == 15.46
    assert round(1.96 * sqrt(0.24 / 400), 3) == 0.048
    assert round(NormalDist().inv_cdf(0.975) * 6, 2) == 11.76
    assert round(NormalDist().inv_cdf(0.525) * 6, 2) == 0.38


_check_practice()
