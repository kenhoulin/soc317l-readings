"""Numbers and figures for chapters/09-clt-standard-error.qmd and its practice set. Summaries only.
Every place's latest routine inspection score is the population, so the true mean is known.
The worked example uses the random sample of bike trips."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

SEED, REPS = 317, 10000


def sample_means(v, n, reps, rng):
    return [mean(rng.choices(v, k=n)) for _ in range(reps)]


def fig_three(v, one, means):
    W, H = 720, 560
    out = []
    specs = [(v, 1, 54.5, 46, f"1. The population: all {len(v):,} scores", BLUE, True),
             (one, 1, 54.5, 46, "2. One sample: 25 scores drawn at random", GREEN, False),
             (means, 0.4, 54.48, 115, f"3. The sampling distribution: the means of {REPS:,} samples of 25", ORANGE, True)]
    for i, (vals, w, lo, k, name, c, pop) in enumerate(specs):
        edges, cnt = bins(vals, lo, w, k)
        share = [q / len(vals) for q in cnt]
        p = Panel(50, 690, 52 + i * 176, 160 + i * 176, 54.5, 100.5, max(share) * 1.05)
        p.bars(edges, share, c, 0.75)
        p.axis(range(55, 101, 5), "Inspection score (points)" if i == 2 else None)
        p.out.append(text(50, p.yt - 16, name, 15, "start", 700))
        m = mean(vals)
        p.out.append(line(p.sx(m), p.yt - 4, p.sx(m), p.yb, INK, 2.5, "6 4"))
        p.out.append(text(p.sx(62), p.yt + 30, f"mean {m:.2f}, SD {sd(vals, pop):.2f}", 14, "start", 700))
        out += p.out
    return doc(W, H, out, "Three histograms: the population, one sample and the sampling distribution of the mean")


def fig_n(allm):
    W, H = 720, 470
    out = [text(W / 2, 24, "Means of 10,000 samples, at three sample sizes", 16, weight=700)]
    for i, (n, vals) in enumerate(allm.items()):
        w, k = (0.5, 51) if n == 4 else (0.4, 64)
        lo = 100.375 - w * k if n == 4 else 74.88
        assert min(vals) >= lo and max(vals) <= lo + w * k
        edges, cnt = bins(vals, lo, w, k)
        share = [q / len(vals) for q in cnt]
        p = Panel(50, 690, 56 + i * 138, 140 + i * 138, 74.5, 101, max(share) * 1.05)
        p.bars(edges, share, [PLUM, ORANGE, BLUE][i], 0.75)
        p.axis(range(75, 101, 5), "Sample mean, inspection score (points)" if i == 2 else None)
        p.out.append(text(60, p.yt + 14, f"n = {n}", 17, "start", 700))
        p.out.append(text(60, p.yt + 34, f"standard error in the simulation: {sd(vals, True):.2f}", 14, "start"))
        out += p.out
    return doc(W, H, out, "Three histograms of sample means that get narrower as the sample size grows")


def fig_root(sigma):
    W, H = 720, 320
    p = Panel(80, 690, 40, 250, 0, 410, sigma * 0.55)
    for t in (1, 2, 3, 4):
        p.out += [line(p.x0, p.sy(t), p.x1, p.sy(t), GRID, 1), text(p.x0 - 10, p.sy(t) + 5, str(t), 13, "end")]
    pts = " ".join(f"{p.sx(n):.1f},{p.sy(sigma / math.sqrt(n)):.1f}" for n in range(4, 411, 2))
    p.out.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="3.5"/>')
    p.axis([0, 25, 100, 200, 300, 400], "Sample size (n)")
    for n in (25, 100, 400):
        se = sigma / math.sqrt(n)
        p.out += [f'<circle cx="{p.sx(n):.1f}" cy="{p.sy(se):.1f}" r="7" fill="{ORANGE}"/>',
                  text(p.sx(n) + (12 if n < 400 else 0), p.sy(se) - 14, f"n = {n}: SE = {se:.2f}", 14, "start" if n < 400 else "end", 700)]
    p.out.append(text(24, 145, "Standard error (points)", 13, rotate=-90))
    return doc(W, H, p.out, "Curve of the standard error falling quickly and then slowly as sample size grows")


def skew(v):
    m, s = mean(v), sd(v, True)
    return sum((x - m) ** 3 for x in v) / len(v) / s ** 3


def variables(data):
    food, trips = data["food"], data["trips"]
    v = col(food, "Score")
    mu, sig = mean(v), sd(v, True)
    rng = random.Random(SEED)
    one = [float(x) for x in rng.choices(v, k=25)]
    rng5 = random.Random(11)
    five = [mean(rng5.choices(v, k=25)) for _ in range(5)]
    allm = {n: sample_means(v, n, REPS, rng) for n in (4, 25, 100)}
    save("09-three.svg", fig_three(v, one, allm[25]))
    save("09-sizes.svg", fig_n(allm))
    save("09-root-n.svg", fig_root(sig))
    # typed numbers
    nine = [(a + b) / 2 for a in (0, 2, 4) for b in (0, 2, 4)]
    assert nine == [0, 1, 2, 1, 2, 3, 2, 3, 4] and mean(nine) == 2
    assert f"{sd(nine, True):.2f}" == "1.15" == f"{sd([0, 2, 4], True) / math.sqrt(2):.2f}" and f"{sd([0,2,4],True):.2f}" == "1.63"
    m25 = sorted(allm[25])
    mid_lo, mid_hi = m25[int(0.025 * REPS)], m25[int(0.975 * REPS)]
    w196 = sum(abs(x - mu) <= 2 * sig / 5 for x in m25) / REPS
    med = sorted(v)[len(v) // 2]
    # claims the prose makes in words
    assert skew(v) < -0.8 and med > mu and max(v) == 100                       # skewed left, stops at 100
    assert abs(mean(m25) - mu) < 0.05
    assert skew(allm[4]) < -0.35 and -0.35 < skew(allm[25]) < -0.1 and -0.15 < skew(allm[100]) < 0   # lean fades
    assert 0.94 < w196 < 0.965
    assert all(abs(x - mu) > 0.005 for x in five) and sum(abs(x - mu) < sig / 5 for x in five) >= 3
    assert abs(sd(one) / 5 - sig / 5) < 0.3
    t = col(trips, "Minutes")
    tm, ts = mean(t), sd(t)
    se = ts / math.sqrt(len(t))
    true = data["trips_pop"]["mean"]
    assert abs(tm - true) / se < 1 and tm > true                               # landed well within one SE
    assert f(abs(tm - true)) == f(float(f"{tm:.3f}") - float(f"{true:.3f}"))   # the printed subtraction gives the printed gap
    assert sorted(t)[len(t) // 2] < tm                                         # typical trip is short
    cols = data["food_columns"]
    c = letter(cols, "Score")
    ct = letter(data["trips_columns"], "Minutes")
    R = f"{ct}2:{ct}{len(t) + 1}"
    last = len(v) + 1
    pick = f"INDEX({c}:{c},RANDBETWEEN(2,{last}))"
    out = {
        "mu": f(mu), "sigma": f(sig), "N": f"{len(v):,}", "max": f(max(v), 0), "min": f(min(v), 0), "median": f(med, 0),
        "top_pct": pct(sum(x >= 90 for x in v) / len(v), 0),
        "one": {"mean": f(mean(one)), "sd": f(sd(one)), "se": f(sd(one) / 5), "gap": f(abs(mean(one) - mu))},
        "five": {f"m{i + 1}": f(x) for i, x in enumerate(five)},
        "reps": f"{REPS:,}",
        "mid_lo": f(mid_lo, 0), "mid_hi": f(mid_hi, 0),
        "trip": {"n": str(len(t)), "mean": f(tm), "mean3": f(tm, 3), "s": f(ts), "root": f(math.sqrt(len(t))), "se": f(se),
                 "se_sec": f(60 * se, 0), "median": f(sorted(t)[len(t) // 2], 0)},
        "true": {"mean": f(true), "mean3": f(true, 3), "N": f"{data['trips_pop']['n']:,}", "gap": f(abs(tm - true)), "ses": f(abs(tm - true) / se)},
        "within2se": pct(w196, 1), "two_se": f(2 * sig / 5),
        "col": c, "colm": ct,
        "game": "=AVERAGE(" + ",".join([pick] * 4) + ")",
        "x": {"mean": f"=AVERAGE({R})", "sd": f"=STDEV.S({R})", "n": f"=COUNT({R})",
              "se": f"=STDEV.S({R})/SQRT(COUNT({R}))"},
    }
    # Section 5 uses the small files bike-trips-small.xlsx and restaurants-campus.xlsx (every place in ZIP code 78705).
    ts, fs = col(data["trips_s"], "Minutes"), data["food_s"]
    assert len(ts) == len(data["trips_s"]) <= 150 and len(fs) <= 194 and all(r["ZIP"] == "78705" for r in fs)
    assert letter(data["trips_s_columns"], "Minutes") == ct and letter(data["food_s_columns"], "Score") == c
    ts_full = sd(t)
    sR = f"{ct}2:{ct}{len(ts) + 1}"
    s_se = sd(ts) / math.sqrt(len(ts))
    assert s_se > se and abs(sd(ts) - ts_full) < 1                              # prose: fewer trips, larger standard error; the SD hardly moved
    spick = f"INDEX({c}:{c},RANDBETWEEN(2,{len(fs) + 1}))"
    fv = col(fs, "Score")
    out["sm"] = {"draw": f"=INDEX(&#36;{c}&#36;2:&#36;{c}&#36;{len(fs) + 1},RANDBETWEEN(1,{len(fs)}))", "food_mean": f(mean(fv)), "food_se4": f(sd(fv, True) / 2, 1),
                 "n": str(len(ts)), "mean": f(mean(ts)), "s": f(sd(ts)), "se": f(s_se), "food_n": str(len(fs)),
                 "game": "=AVERAGE(" + ",".join([spick] * 4) + ")",
                 "x": {"mean": f"=AVERAGE({sR})", "sd": f"=STDEV.S({sR})", "n": f"=COUNT({sR})", "se": f"=STDEV.S({sR})/SQRT(COUNT({sR}))"}}
    for n in (4, 25, 100):
        out[f"n{n}"] = {"mean": f(mean(allm[n])), "se": f(sd(allm[n], True)), "formula": f(sig / math.sqrt(n)),
                        "root": f(math.sqrt(n), 0)}
    out["n400"] = {"formula": f(sig / 20)}
    return out


def _check_practice():
    """Typed answers in exercises/09-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import sqrt
    from statistics import stdev
    d = [20, 25, 30, 30, 35, 40, 45, 50, 55]
    assert round(stdev(d), 1) == 11.7 and round(stdev(d) / 3, 2) == 3.91
    assert 10 / sqrt(25) == 2 and 10 / sqrt(100) == 1 and 10 / sqrt(400) == 0.5


_check_practice()
