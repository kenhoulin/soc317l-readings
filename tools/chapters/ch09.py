"""Numbers and figures for chapters/09-clt-standard-error.qmd and its practice set. Summaries only.
The 253 Sleep Study answers for Drinks play the part of a whole population, so the true mean is known."""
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
    mu = mean(v)
    specs = [(v, 1, 25, "1. The population: all 253 students", BLUE, "students", -0.5),
             (one, 1, 25, "2. One sample: 25 students drawn at random", GREEN, "students", -0.5),
             (means, 0.25, 100, f"3. The sampling distribution: the means of {REPS:,} samples of 25", ORANGE, "samples", -0.125)]
    for i, (vals, w, k, name, c, unit, lo) in enumerate(specs):
        edges, cnt = bins(vals, lo, w, k)
        share = [q / len(vals) for q in cnt]
        p = Panel(50, 690, 52 + i * 176, 160 + i * 176, -0.5, 24.5, max(share) * 1.05)
        p.bars(edges, share, c, 0.75)
        p.axis(range(0, 25, 4), "Drinks per week" if i == 2 else None)
        p.out.append(text(50, p.yt - 16, name, 15, "start", 700))
        m = mean(vals)
        p.out.append(line(p.sx(m), p.yt - 4, p.sx(m), p.yb, INK, 2.5, "6 4"))
        p.out.append(text((p.sx(m) + 8, p.sx(13), p.sx(m) + 60)[i], p.yt + 12, f"mean {m:.2f}, SD {sd(vals, True) if i != 1 else sd(vals):.2f}", 14, "start", 700))
        out += p.out
    return doc(W, H, out, "Three histograms: the population, one sample and the sampling distribution of the mean")


def fig_n(allm):
    W, H = 720, 470
    out = [text(W / 2, 24, "Means of 10,000 samples, at three sample sizes", 16, weight=700)]
    for i, (n, vals) in enumerate(allm.items()):
        w = 0.25
        edges, cnt = bins([min(x, 15.99) for x in vals], -0.125, w, 65)
        share = [q / len(vals) for q in cnt]
        p = Panel(50, 690, 56 + i * 138, 140 + i * 138, -0.1, 14, max(share) * 1.05)
        q = 0
        p.bars(edges[:57], share[:56], [PLUM, ORANGE, BLUE][i], 0.75)
        p.axis(range(0, 15, 2), "Sample mean, drinks per week" if i == 2 else None)
        p.out.append(text(690, p.yt + 14, f"n = {n}", 17, "end", 700))
        p.out.append(text(690, p.yt + 34, f"standard error {sd(vals, True):.2f}", 14, "end"))
        out += p.out
    return doc(W, H, out, "Three histograms of sample means that get narrower as the sample size grows")


def fig_root(sigma):
    W, H = 720, 320
    p = Panel(80, 690, 40, 250, 0, 410, sigma * 0.55)
    for t in (0.5, 1, 1.5, 2):
        p.out += [line(p.x0, p.sy(t), p.x1, p.sy(t), GRID, 1), text(p.x0 - 10, p.sy(t) + 5, f"{t:.1f}", 13, "end")]
    pts = " ".join(f"{p.sx(n):.1f},{p.sy(sigma / math.sqrt(n)):.1f}" for n in range(4, 411, 2))
    p.out.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="3.5"/>')
    p.axis([0, 25, 100, 200, 300, 400], "Sample size (n)")
    for n in (25, 100, 400):
        se = sigma / math.sqrt(n)
        p.out += [f'<circle cx="{p.sx(n):.1f}" cy="{p.sy(se):.1f}" r="7" fill="{ORANGE}"/>',
                  text(p.sx(n) + (12 if n < 400 else 0), p.sy(se) - 14, f"n = {n}: SE = {se:.2f}", 14, "start" if n < 400 else "end", 700)]
    p.out.append(text(24, 145, "Standard error (drinks)", 13, rotate=-90))
    return doc(W, H, p.out, "Curve of the standard error falling quickly and then slowly as sample size grows")


def variables(data):
    s = data["sleep"]
    v = col(s, "Drinks")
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
    m25 = allm[25]
    within1 = sum(abs(x - mu) <= 1 for x in m25) / REPS
    w196 = sum(abs(x - mu) <= 2 * sig / 5 for x in m25) / REPS
    wk = col(s, "WeekdaySleep")
    gp = col(s, "GPA")
    cols = data["sleep_columns"]
    last = len(s) + 1
    c, cw = letter(cols, "Drinks"), letter(cols, "WeekdaySleep")
    R = lambda q: f"{q}2:{q}{last}"
    out = {
        "mu": f(mu), "sigma": f(sig), "N": str(len(v)), "max": f(max(v), 0), "s": f(sd(v)),
        "one": {"mean": f(mean(one)), "sd": f(sd(one)), "se": f(sd(one) / 5), "gap": f(abs(mean(one) - mu))},
        "five": {f"m{i + 1}": f(x) for i, x in enumerate(five)},
        "five_lo": f(min(five)), "five_hi": f(max(five)),
        "reps": f"{REPS:,}",
        "gpa": {"mean": f(mean(gp)), "s": f(sd(gp)), "se": f(sd(gp) / math.sqrt(len(gp)), 3)},
        "week": {"n": str(len(wk)), "mean": f(mean(wk)), "s": f(sd(wk)), "root": f(math.sqrt(len(wk))),
                 "se": f(sd(wk) / math.sqrt(len(wk)), 3), "se_min": f(60 * sd(wk) / math.sqrt(len(wk)), 1)},
        "within1": pct(within1, 0), "within2se": pct(w196, 1), "two_se": f(2 * sig / 5),
        "col": c, "colw": cw,
        "x": {"mean": f"=AVERAGE({R(cw)})", "sd": f"=STDEV.S({R(cw)})", "n": f"=COUNT({R(cw)})",
              "se": f"=STDEV.S({R(cw)})/SQRT(COUNT({R(cw)}))"},
    }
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
