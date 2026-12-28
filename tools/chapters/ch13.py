"""Numbers and figures for chapters/13-t-test.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403


def block(rows, key, value):
    """Excel rows (first, last) of one block of a sorted file."""
    idx = [i for i, r in enumerate(rows) if r[key] == value]
    assert idx == list(range(idx[0], idx[-1] + 1)), value
    return idx[0] + 2, idx[-1] + 2


def commas(o, r):
    """Thousands separators for the two means when they are counts of trips."""
    o.update({k: f"{r[k]:,.0f}" for k in ("m1", "m2")})
    return o


def fig_dots(a, b):
    W, H = 720, 300
    p = Panel(130, 690, 30, 235, 6, 24, 1)
    for y, v, name, k, shape in ((85, a, "Weekdays", BLUE, circle), (180, b, "Weekends", ORANGE, diamond)):
        p.out.append(line(p.sx(6), y, p.sx(24), y, GRID, 1))
        for x, o in zip(v, fan(v, 31, 11)):
            p.out.append(shape(p.sx(x), y + o, 5.5 if shape is circle else 6.5, k, 0.7))
        m = mean(v)
        p.out += [line(p.sx(m), y - 38, p.sx(m), y + 38, INK, 3), halo(p.sx(m), y - 43, f"mean {m:.1f}"), text(118, y + 5, name, 15, "end", 700)]
    p.axis(range(6, 25, 2), "Average length of that day's trips (minutes)")
    return doc(W, H, p.out, "Average trip length on 20 weekdays and 20 weekend days")


def fig_curves():
    W, H = 720, 320
    p = Panel(40, 680, 30, 255, -5, 5, 0.42)
    curve(p, N01.pdf, MUTED, 3, "7 5")
    curve(p, lambda v: t_pdf(v, 3), ORANGE, 3.5)
    shade(p, lambda v: t_pdf(v, 3), 2, 5, ORANGE, 0.35)
    shade(p, lambda v: t_pdf(v, 3), -5, -2, ORANGE, 0.35)
    p.axis(range(-5, 6), "Standard errors from the center", lambda t: f(t, 0))
    p.out += [text(p.sx(0.75), p.sy(0.36), "normal curve", 15, "start", 700, MUTED),
              text(p.sx(2.35), p.sy(0.13), "t curve, two groups", 15, "start", 700, ORANGE), text(p.sx(2.35), p.sy(0.13) + 19, "with 5 people in all", 15, "start", 700, ORANGE)]
    return doc(W, H, p.out, "The normal curve and a t curve with 3 degrees of freedom")


def fig_change(d):
    W, H = 720, 330
    p = Panel(60, 690, 40, 265, -22.5, 22.5, 36)
    n = {}
    for x in d:
        n[int(x)] = n.get(int(x), 0) + 1
    assert min(n) >= -22 and max(n) <= 22 and max(n.values()) <= 34, (min(n), max(n), max(n.values()))
    for k, c in n.items():
        fill = ORANGE if k < 0 else GREEN if k > 0 else MUTED
        p.out.append(rect(p.sx(k - 0.42), p.sy(c), p.sx(k + 0.42) - p.sx(k - 0.42), p.yb - p.sy(c), fill, 0.8))
    m = mean(d)
    p.out += [line(p.sx(m), 52, p.sx(m), 265, INK, 3, "6 4"), text(p.sx(m) - 10, 60, f"mean change {f(m, 1)}", 15, "end", 700),
              text(p.sx(-13), 150, f"{sum(x < 0 for x in d)} places went down", 15, "middle", 700, ORANGE),
              text(p.sx(12), 150, f"{sum(x > 0 for x in d)} places went up", 15, "middle", 700, GREEN)]
    p.axis(range(-20, 21, 5), "Change in score, latest minus previous (points)", lambda t: f(t, 0) if t <= 0 else f"+{t}")
    return doc(W, H, p.out, "Changes in inspection score in ZIP code 78745")


def variables(data):
    s, days, pairs = data["daysample"], data["days"], data["pairs"]
    wk, we = (lambda r: r["DayType"] == "Weekday"), (lambda r: r["DayType"] == "Weekend")
    a, b = col(s, "MeanMinutes", wk), col(s, "MeanMinutes", we)
    mi, tr = t_two(a, b), t_two(col(s, "Trips", wk), col(s, "Trips", we))
    ami, atr = t_two(col(days, "MeanMinutes", wk), col(days, "MeanMinutes", we)), t_two(col(days, "Trips", wk), col(days, "Trips", we))
    assert block(s, "DayType", "Weekday") == (2, 21) and block(s, "DayType", "Weekend") == (22, 41)
    # the SE formula in the chapter equals Excel's type 2 when the groups are the same size
    assert abs(mi["se"] - math.sqrt(mi["s1"] ** 2 / 20 + mi["s2"] ** 2 / 20)) < 1e-12
    assert mi["p"] < 0.001 and tr["p"] > 0.10 and atr["p"] < 0.001 and ami["p"] < 0.001 and mi["pw"] < 0.001 and tr["pw"] > 0.10
    assert sum(x >= 20 for x in b) == 1 and sum(x < 10 for x in b) == 2 and sum(x > 14.7 for x in a) == 2  # alt text
    save("13-dots.svg", fig_dots(a, b))
    save("13-curves.svg", fig_curves())
    # pairs
    def zips(z):
        rows = [r for r in pairs if r["ZIP"] == z]
        return [float(r["PreviousScore"]) for r in rows], [float(r["LatestScore"]) for r in rows]
    x, y = zips("78745")
    d = [v - u for u, v in zip(x, y)]
    pr, un = t_one(d), t_two(y, x)
    assert abs(pr["m"] - un["gap"]) < 1e-9 and pr["p"] < 0.001 and 0.05 < un["p"] < 0.06
    save("13-change.svg", fig_change(d))
    first, last = block(pairs, "ZIP", "78745")
    camp = t_one([v - u for u, v in zip(*zips("78705"))])
    assert camp["p"] > 0.8
    groups = {}
    for r in pairs:
        if r["ZIP"]:
            groups.setdefault(r["ZIP"], []).append(float(r["LatestScore"]) - float(r["PreviousScore"]))
    big = {z: t_one(v) for z, v in groups.items() if len(v) >= 30}
    sig = [z for z, q in big.items() if q["p"] < 0.05]
    assert "78745" in sig and len(sig) > 2 * 0.05 * len(big)
    # spot the mistake 4: East against South Austin directly (chapter 11's two tests against 90)
    food = data["food"]
    ea, so = (col(food, "Score", lambda r, z=z: r["ZIP"] == z) for z in ("78702", "78704"))
    es = t_two(ea, so)
    assert t_one(ea, 90)["p"] > 0.05 > t_one(so, 90)["p"] and es["p"] > 0.5
    # typed: the paid-work example (25 and 25, means 14 and 12, SDs 4 and 3) and its changes
    se = lambda s1, s2, n: math.sqrt(s1 ** 2 / n + s2 ** 2 / n)
    assert se(4, 3, 25) == 1 and f"{t2(2, 48):.3f}" == "0.051" and f"{2 * N01.cdf(-2):.3f}" == "0.046"
    assert f"{t2(3, 48):.3f}" == "0.004" and se(4, 3, 100) == 0.5 and se(8, 6, 25) == 2
    # typed: paired example (9 students, mean change 0.5, SD 0.75)
    assert 0.75 / 3 == 0.25 and f"{t2(2, 8):.3f}" == "0.081"
    # figure 13-curves (df 3): beyond 2 on both sides
    assert f"{100 * t2(2, 3):.0f}" == "14" and f"{100 * 2 * N01.cdf(-2):.0f}" == "5"
    assert f"{t_crit(.05, 3):.2f}" == "3.18" and f"{t_crit(.05, 38):.2f}" == "2.02" and f"{t_crit(.05, 200):.2f}" == "1.97"
    # typed: widget prompts (means 10 and 12, SD 3, n 20)
    w = lambda m1, m2, sdv, n: t_summary(m1, sdv, n, m2, sdv, n)
    q = w(10, 12, 3, 20)
    assert f"{q['t']:.2f}" == "-2.11" and f"{q['p']:.3f}" == "0.042" and f"{w(10, 12, 4.5, 20)['p']:.3f}" == "0.168"
    assert f"{w(10, 11, 3, 80)['p']:.3f}" == "0.037" and w(10, 11, 3, 40)["p"] > 0.05 and f"{1 - q['p'] / 2:.3f}" == "0.979" and f"{w(10, 12, 3, 10)['p']:.3f}" == "0.153"
    dc, pc = data["daysample_columns"], data["pairs_columns"]
    m, t = letter(dc, "MeanMinutes"), letter(dc, "Trips")
    c1, c2 = letter(pc, "PreviousScore"), letter(pc, "LatestScore")
    R = lambda c, i, j: f"{c}{i}:{c}{j}"
    ra, rb, rx, ry = R(m, 2, 21), R(m, 22, 41), R(c1, first, last), R(c2, first, last)
    # Section 5 uses the small file inspection-pairs-small.xlsx: 150 places drawn at random from ZIP code 78745.
    ps = data["pairs_s"]
    assert len(ps) <= 150 and all(q["ZIP"] == "78745" for q in ps) and [letter(data["pairs_s_columns"], k) for k in ("PreviousScore", "LatestScore")] == [c1, c2]
    sx_, sy_ = [float(q["PreviousScore"]) for q in ps], [float(q["LatestScore"]) for q in ps]
    spr, sun = t_one([v - u for u, v in zip(sx_, sy_)]), t_two(sy_, sx_)
    # prose: scores fell, the paired test is far below 0.001, and the wrong (unpaired) test gives a much larger p
    assert spr["m"] < 0 and spr["p"] < 0.001 and sun["p"] > 0.05   # the wrong test lands on the other side of 0.05
    sl = len(ps) + 1
    small = {"n": str(len(ps)), "last": str(sl), "before": f(mean(sx_)), "after": f(mean(sy_)), "p": pval(spr["p"]), "psci": sci(spr["p"], 3).replace("\u2212", "-"),
             "up_p": f(sun["p"], 3), "paired": f"=T.TEST({R(c1, 2, sl)},{R(c2, 2, sl)},2,1)", "m1": f"=AVERAGE({R(c1, 2, sl)})", "m2": f"=AVERAGE({R(c2, 2, sl)})"}
    pk = dict(pack_1(pr), before=f(mean(x)), after=f(mean(y)), down=str(sum(v < 0 for v in d)), up=str(sum(v > 0 for v in d)), same=str(sum(v == 0 for v in d)),
              first=str(first), last=str(last), up_p=f(un["p"], 3), up_se=f(un["se"], 3), up_t=f(un["t"]), up_s1=f(un["s2"]), up_s2=f(un["s1"]))
    return {"mi": dict(pack_t(mi), psci=sci(mi["p"], 3).replace("\u2212", "-"), v1=f(mi["s1"] ** 2), v2=f(mi["s2"] ** 2), q1=f(mi["s1"] ** 2 / 20, 3), q2=f(mi["s2"] ** 2 / 20, 3)),
            "tr": commas(pack_t(tr, 0), tr), "ami": pack_t(ami), "atr": commas(pack_t(atr, 0), atr), "pair": pk, "camp": pack_1(camp), "es": pack_t(es),
            # figure 13-curves: percent beyond 2 on both sides, t with 3 df and the normal curve
            "curves": {"tpct": f(100 * t2(2, 3), 0), "npct": f(100 * 2 * N01.cdf(-2), 0)},
            "zips": {"n": str(len(big)), "sig": str(len(sig)), "chance": f(0.05 * len(big), 0)},
            "sm": small, "col": m, "tcol": t, "c1": c1, "c2": c2, "zipcol": letter(pc, "ZIP"),
            "x": {"m1": f"=AVERAGE({ra})", "m2": f"=AVERAGE({rb})", "s1": f"=STDEV.S({ra})", "s2": f"=STDEV.S({rb})", "n1": f"=COUNT({ra})", "n2": f"=COUNT({rb})",
                  "ttest": f"=T.TEST({ra},{rb},2,2)", "trips": f"=T.TEST({R(t, 2, 21)},{R(t, 22, 41)},2,2)", "paired": f"=T.TEST({rx},{ry},2,1)",
                  "unpaired": f"=T.TEST({rx},{ry},2,2)", "ra": ra, "rb": rb}}


def _check_practice():
    """Typed answers in exercises/13-*.qmd (hand-worked examples, not dataset numbers)."""
    r = lambda x, d: round(x, d)
    # Q1 to Q7: two clinics, 50 patients each, mean waits 27 and 24, SDs 5 and 5; then SDs 10 and 10
    assert r(math.sqrt(25 / 50 + 25 / 50), 6) == 1 and r(t2(3, 98), 3) == 0.003 and 50 + 50 - 2 == 98
    assert r(math.sqrt(100 / 50 + 100 / 50), 6) == 2 and r(t2(1.5, 98), 3) == 0.137
    # Q8, Q9: 16 tenants, mean change 45, SD 60
    assert 60 / 4 == 15 and 45 / 15 == 3 and r(t2(3, 15), 3) == 0.009
    # Q12
    assert r(t2(2.5, 28), 4) == 0.0186 and r(t2(2.5, 28), 3) == 0.019


_check_practice()
