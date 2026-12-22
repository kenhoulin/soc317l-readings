"""Numbers and figures for chapters/10-statistical-significance.qmd and its practice set. Summaries only.
The p-values for the Sleep Study come from shuffling the group labels (10,000 shuffles, fixed seed)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

SEED, REPS = 317, 10000


def shuffle_test(rows, group, val):
    a = col(rows, val, lambda r: r[group] == "1")
    b = col(rows, val, lambda r: r[group] == "0")
    obs = mean(a) - mean(b)
    pool, na, tot = a + b, len(a), sum(a) + sum(b)
    nb = len(b)
    rng = random.Random(SEED)
    diffs = []
    for _ in range(REPS):
        sa = sum(rng.sample(pool, na))
        diffs.append(sa / na - (tot - sa) / nb)
    hits = sum(abs(d) >= abs(obs) - 1e-12 for d in diffs)
    return a, b, obs, diffs, hits


def fig_coin():
    W, H = 720, 320
    ways = [math.comb(10, k) for k in range(11)]
    p = Panel(60, 690, 40, 245, -0.5, 10.5, 275)
    for k, w in enumerate(ways):
        hot = k in (0, 1, 9, 10)
        x = p.sx(k)
        p.out.append(rect(x - 22, p.sy(w), 44, p.yb - p.sy(w), ORANGE if hot else BLUE, 0.85))
        p.out.append(text(x, p.sy(w) - 7, str(w), 14, weight=700))
    p.axis(range(11), "Number of heads in 10 flips of a fair coin")
    p.out += [text(p.sx(0.5), 150, "as far out", 14, weight=700, fill=ORANGE), text(p.sx(0.5), 168, "the other way", 14, weight=700, fill=ORANGE),
              text(p.sx(9.5), 150, "9 or more", 14, weight=700, fill=ORANGE), text(p.sx(9.5), 168, "heads", 14, weight=700, fill=ORANGE)]
    return doc(W, H, p.out, "Bar chart of the 1,024 equally likely results of ten coin flips, with 0, 1, 9 and 10 heads highlighted")


def fig_shuffle(diffs, obs, hits):
    W, H = 720, 340
    mins = [60 * d for d in diffs]
    o = abs(60 * obs)
    w = o / 9  # bin edges fall exactly on the observed gap
    k = 2 * 20
    edges, cnt = bins([max(min(m, 19.99 * w), -20 * w) for m in mins], -20 * w, w, k)
    p = Panel(50, 690, 70, 260, -36, 36, max(cnt) * 1.05)
    keep = [i for i in range(k) if edges[i] >= -36 and edges[i + 1] <= 36.01]
    for i in keep:
        hot = edges[i + 1] <= -o + 1e-6 or edges[i] >= o - 1e-6
        a, b = p.sx(edges[i]), p.sx(edges[i + 1])
        p.out.append(rect(a + 0.7, p.sy(cnt[i]), b - a - 1.4, p.yb - p.sy(cnt[i]), ORANGE if hot else BLUE, 0.8))
    p.axis(range(-30, 31, 10), "Gap in average sleep between the shuffled groups (minutes)", lambda t: f(t, 0))
    p.out += [line(p.sx(-o), 62, p.sx(-o), p.yb, INK, 2.5, "6 4"), line(p.sx(o), 62, p.sx(o), p.yb, INK, 2.5, "6 4"),
              text(p.sx(-o) - 8, 78, "the real gap:", 14, "end", 700), text(p.sx(-o) - 8, 96, f"{f(60 * obs, 0)} minutes", 14, "end", 700),
              text(p.sx(o) + 8, 78, "just as far out", 14, "start", 700), text(p.sx(o) + 8, 96, "the other way", 14, "start", 700),
              text(W / 2, 28, f"{hits} of {REPS:,} shuffles gave a gap this large or larger", 16, weight=700)]
    return doc(W, H, p.out, "Histogram of 10,000 shuffled gaps with the two tails beyond the real gap highlighted")


def variables(data):
    s = data["sleep"]
    a, b, obs, diffs, hits = shuffle_test(s, "EarlyClass", "AverageSleep")
    save("10-coin.svg", fig_coin())
    save("10-shuffle.svg", fig_shuffle(diffs, obs, hits))
    a2, b2, obs2, _, hits2 = shuffle_test(s, "AllNighter", "GPA")
    a3, b3, obs3, _, hits3 = shuffle_test(s, "Gender", "AverageSleep")
    p, p2, p3 = hits / REPS, hits2 / REPS, hits3 / REPS
    assert 0.01 < p < 0.05 and p2 > 0.05 and p3 > 0.05
    # coin arithmetic typed in the chapter and practice set
    c = [math.comb(10, k) for k in range(11)]
    assert sum(c) == 1024 and c[9] + c[10] == 11 and f"{22 / 1024:.3f}" == "0.021" and f"{11/1024:.3f}" == "0.011"
    assert 2 * (c[8] + c[9] + c[10]) == 112 and f"{112 / 1024:.3f}" == "0.109"
    assert f"{100 * (1 - 0.95 ** 20):.0f}" == "64" and f"{2/1024:.3f}" == "0.002"
    g = lambda x: {"n1": str(len(x[0])), "n0": str(len(x[1])), "m1": f(mean(x[0])), "m0": f(mean(x[1]))}
    out = {"reps": f"{REPS:,}",
           "early": dict(g((a, b)), diff=f(obs), min=f(abs(60 * obs), 0), hits=str(hits), p=f(p, 3), pct=pct(p)),
           "night": dict(g((a2, b2)), diff=f(obs2), gap=f(abs(obs2)), hits=f"{hits2:,}", p=f(p2, 2), pct=pct(p2, 0)),
           "sex": dict(g((a3, b3)), gap_min=f(abs(60 * obs3), 0), hits=f"{hits3:,}", p=f(p3, 2))}
    return out


def _check_practice():
    """Typed answers in exercises/10-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import comb
    tail = sum(comb(100, k) for k in range(60, 101)) / 2 ** 100
    assert round(tail, 4) == 0.0284 and round(2 * tail, 3) == 0.057 and round(2 / 64, 3) == 0.031
    b10 = sum(comb(10, k) for k in (9, 10)) / 1024
    assert round(b10, 3) == 0.011 and round(2 * b10, 3) == 0.021


_check_practice()
