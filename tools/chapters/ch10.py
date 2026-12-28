"""Numbers and figures for chapters/10-statistical-significance.qmd and its practice set. Summaries only.
The p-values for the shelter data come from shuffling the group labels (10,000 shuffles, fixed seed)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

SEED, REPS = 317, 10000


def shuffle_test(rows, group, val, first, second):
    a = col(rows, val, lambda r: r[group] == first)
    b = col(rows, val, lambda r: r[group] == second)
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


def fig_coin_eight():
    """Step 3: the same bars as Figure 1, with the count for eight heads added up on each side."""
    W, H = 720, 410
    ways = [math.comb(10, k) for k in range(11)]
    p = Panel(70, 700, 75, 310, -0.5, 10.5, 275)
    for k, w in enumerate(ways):
        hot = k <= 2 or k >= 8
        x = p.sx(k)
        p.out.append(rect(x - 22, p.sy(w), 44, p.yb - p.sy(w), ORANGE if hot else BLUE, 0.85))
        p.out.append(text(x, p.sy(w) - 7, str(w), 14, weight=700))
    p.axis(range(11))
    p.out += [text(8, p.yb + 19, "Heads", 13, "start", 700), text(8, p.yb + 39, "Tails", 13, "start", 700)]
    p.out += [text(p.sx(k), p.yb + 39, str(10 - k), 13) for k in range(11)]
    p.out += [f'<rect x="{p.sx(8) - 16:.1f}" y="{p.yb + 6:.1f}" width="32" height="40" rx="6" fill="none" stroke="{ORANGE}" stroke-width="2"/>',
              text(p.sx(8), p.yb + 62, "your result", 14, weight=700, fill=ORANGE),
              text((p.x0 + p.x1) / 2, p.yb + 86, "Number of heads and tails in 10 flips of a fair coin", 13)]
    y = p.sy(ways[8]) - 32
    for ks, label in (((0, 1, 2), "8 or more tails"), ((8, 9, 10), "8 or more heads")):
        a, b = p.sx(ks[0]) - 22, p.sx(ks[-1]) + 22
        p.out += [line(a, y, b, y, ORANGE), line(a, y, a, y + 8, ORANGE), line(b, y, b, y + 8, ORANGE),
                  text((a + b) / 2, y - 30, label, 14, weight=700, fill=ORANGE),
                  text((a + b) / 2, y - 11, " + ".join(str(ways[k]) for k in ks) + f" = {sum(ways[k] for k in ks)} ways", 14, weight=700, fill=ORANGE)]
    side = sum(ways[8:])
    p.out.append(text(W / 2, 28, f"This extreme or more: {side} + {side} = {2 * side} of the {sum(ways):,} ways", 16, weight=700))
    return doc(W, H, p.out, "Bar chart of the 1,024 results of ten coin flips, with 8 or more heads and 8 or more tails highlighted and added up")


def fig_shuffle(diffs, obs, hits):
    W, H = 720, 340
    o = abs(obs)
    w = o / 4  # bin edges fall exactly on the observed gap
    k = 2 * 16
    edges, cnt = bins([max(min(d, 15.99 * w), -16 * w) for d in diffs], -16 * w, w, k)
    lim = 16 * w
    p = Panel(50, 690, 70, 260, -lim, lim, max(cnt) * 1.05)
    for i in range(k):
        hot = edges[i + 1] <= -o + 1e-6 or edges[i] >= o - 1e-6
        a, b = p.sx(edges[i]), p.sx(edges[i + 1])
        p.out.append(rect(a + 0.7, p.sy(cnt[i]), b - a - 1.4, p.yb - p.sy(cnt[i]), ORANGE if hot else BLUE, 0.8))
    p.axis(range(-15, 16, 5), "Gap in average days after shuffling (black dogs minus other dogs)", lambda t: f(t, 0))
    p.out += [line(p.sx(-o), 62, p.sx(-o), p.yb, INK, 2.5, "6 4"), line(p.sx(o), 62, p.sx(o), p.yb, INK, 2.5, "6 4"),
              text(p.sx(-o) - 8, 78, "the real gap:", 14, "end", 700), text(p.sx(-o) - 8, 96, f"{f(obs, 1)} days", 14, "end", 700),
              text(p.sx(o) + 8, 78, "just as far out", 14, "start", 700), text(p.sx(o) + 8, 96, "the other way", 14, "start", 700),
              text(W / 2, 28, f"{hits:,} of {REPS:,} shuffles gave a gap this large or larger", 16, weight=700)]
    return doc(W, H, p.out, "Histogram of 10,000 shuffled gaps with the two tails beyond the real gap highlighted")


def variables(data):
    a, b, obs, diffs, hits = shuffle_test(data["dogs"], "BlackCoat", "DaysInShelter", "Yes", "No")
    save("10-coin.svg", fig_coin())
    save("10-coin-eight.svg", fig_coin_eight())
    save("10-shuffle.svg", fig_shuffle(diffs, obs, hits))
    a2, b2, obs2, diffs2, hits2 = shuffle_test(data["pets"], "Species", "DaysInShelter", "Dog", "Cat")
    p, p2 = hits / REPS, hits2 / REPS
    se = math.sqrt(sd(a) ** 2 / len(a) + sd(b) ** 2 / len(b))
    # claims made in words
    assert obs < 0 and 0.12 < p < 0.30                 # black dogs waited less; not significant, not at 0.10 either
    assert p2 < 0.001 and obs2 > 15                    # "p < 0.001": fewer than 10 of 10,000 shuffles
    assert 2.8 * se > 2 * abs(obs)                     # a real gap of a few days could easily be missed
    assert max(map(abs, diffs)) < 16 * abs(obs) / 4 and sum(abs(d) <= 10 for d in diffs) > 0.99 * REPS
    # coin arithmetic typed in the chapter and practice set
    c = [math.comb(10, k) for k in range(11)]
    assert sum(c) == 1024 and c[9] + c[10] == 11 and f"{22 / 1024:.3f}" == "0.021" and f"{11/1024:.3f}" == "0.011"
    assert (c[8], c[9], c[10]) == (45, 10, 1) and 2 * (c[8] + c[9] + c[10]) == 2 * 56 == 112 and f"{112 / 1024:.3f}" == "0.109"
    assert f"{100 * (1 - 0.95 ** 20):.0f}" == "64" and f"{2/1024:.3f}" == "0.002"
    # the error explorer (widgets/10-error-explorer.js): null 90, assumed SD 8, true average 88, n = 100, sample average 88.2
    def beta(alpha, d=2, n=100):
        z, shift = N01.inv_cdf(1 - alpha / 2), d / (8 / math.sqrt(n))
        return N01.cdf(z - shift) - N01.cdf(-z - shift)
    js = (ROOT / "widgets" / "10-error-explorer.js").read_text(encoding="utf-8")
    assert f"var MISS = {[round(100 * beta(i / 100)) for i in range(1, 11)]};" in js   # the widget's misses in 100 studies
    assert f"var P = {2 * N01.cdf((88.2 - 90) / (8 / math.sqrt(100))):.3f};" in js      # typed in the chapter: p = 0.024
    # typed percents for the coin, and the percents quoted in the chapter
    assert f"{100 * 11 / 1024:.0f}" == "1" and f"{100 * 22 / 1024:.0f}" == "2"
    assert f(mean(a), 1) == f(mean(a2), 1)               # typed: "by coincidence, the same figure as the black dogs"
    ex = {"half": f(100 * math.comb(1000, 500) / 2 ** 1000, 1), "twenty": f(100 * (1 - 0.95 ** 20), 0),
          "beta05": f(100 * beta(0.05), 0), "beta01": f(100 * beta(0.01), 0)}
    g = lambda x, y: {"n1": f"{len(x):,}", "n0": f"{len(y):,}", "m1": f(mean(x), 1), "m0": f(mean(y), 1)}
    return {"reps": f"{REPS:,}", "ex": ex,
            "dogs": dict(g(a, b), gap=f(abs(obs), 1), hits=f"{hits:,}", p=f(p, 3), pct=pct(p, 0)),
            "pets": dict(g(a2, b2), gap=f(abs(obs2), 1), hits=f"{hits2:,}")}


def _check_practice():
    """Typed answers in exercises/10-*.qmd (hand-worked examples, not dataset numbers)."""
    from math import comb
    tail = sum(comb(100, k) for k in range(60, 101)) / 2 ** 100
    assert round(tail, 4) == 0.0284 and round(2 * tail, 3) == 0.057 and round(2 / 64, 3) == 0.031
    b10 = sum(comb(10, k) for k in (9, 10)) / 1024
    assert round(b10, 3) == 0.011 and round(2 * b10, 3) == 0.021


_check_practice()
