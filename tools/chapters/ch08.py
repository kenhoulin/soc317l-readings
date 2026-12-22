"""Numbers and figures for chapters/08-normal-distribution.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

BUS = NormalDist(35, 5)


def fig_rule():
    W, H = 720, 380
    p = Panel(40, 680, 40, 250, 17, 53, 0.084)
    p.shade(BUS, 20, 50, BLUE, 0.18)
    p.shade(BUS, 25, 45, BLUE, 0.28)
    p.shade(BUS, 30, 40, BLUE, 0.42)
    p.curve(BUS)
    p.axis([20, 25, 30, 35, 40, 45, 50])
    p.out.append(line(p.sx(35), p.yt, p.sx(35), p.yb, INK, 2, "6 4"))
    p.out.append(text(p.sx(35), p.yt - 10, "mean = 35 minutes", 14, weight=700))
    for a, b, y, t in ((30, 40, 290, "about 68%: within 1 SD"), (25, 45, 320, "about 95%: within 2 SDs"),
                       (20, 50, 350, "about 99.7%: within 3 SDs")):
        xa, xb = p.sx(a), p.sx(b)
        w = 178 if a == 30 else 192
        m = (xa + xb) / 2
        p.out += [line(xa, y, m - w / 2, y, ORANGE, 3), line(m + w / 2, y, xb, y, ORANGE, 3),
                  line(xa, y - 7, xa, y + 7, ORANGE, 3), line(xb, y - 7, xb, y + 7, ORANGE, 3),
                  text(m, y + 5, t, 14, weight=700)]
    return doc(W, H, p.out, "The 68-95-99.7 rule on a normal curve of bus trip times")


def fig_family():
    W, H = 720, 300
    p = Panel(40, 680, 40, 240, 10, 70, 0.14)
    for d, c, dash in ((NormalDist(35, 5), BLUE, None), (NormalDist(50, 5), GREEN, "9 5"), (NormalDist(35, 10), ORANGE, "3 4")):
        p.curve(d, c, 3.5, 1, dash)
    p.axis(range(10, 71, 10), "Minutes")
    p.out += [text(p.sx(35), p.sy(0.0798) - 10, "mean 35, SD 5", 14, weight=700, fill=BLUE),
              text(p.sx(50), p.sy(0.0798) - 10, "mean 50, SD 5", 14, weight=700, fill=GREEN),
              text(p.sx(21), p.sy(0.026), "mean 35, SD 10", 14, "end", 700, ORANGE)]
    return doc(W, H, p.out, "Three normal curves with different means and standard deviations")


def fig_late():
    W, H = 720, 320
    p = Panel(40, 680, 30, 220, 17, 53, 0.084)
    p.shade(BUS, 40, 53, ORANGE, 0.6)
    p.curve(BUS)
    ticks = [20, 25, 30, 35, 40, 45, 50]
    p.axis(ticks)
    p.out.append(text(40, 262, "", 13))
    for t in ticks:
        z = (t - 35) // 5
        p.out.append(text(p.sx(t), 272, f(z, 0), 13, weight=700, fill=PLUM))
    p.out += [text(W / 2, 256, "minutes (above) and z-scores (below)", 12, fill=MUTED),
              line(p.sx(40), p.yt + 10, p.sx(40), p.yb, INK, 2, "6 4"),
              text(p.sx(43), p.sy(0.052), "Longer than 40 minutes:", 14, "start", 700),
              text(p.sx(43), p.sy(0.052) + 19, "about 16% of mornings", 14, "start", 700),
              line(p.sx(43.6), p.sy(0.040), p.sx(41.4), p.sy(0.014), INK, 1.5)]
    return doc(W, H, p.out, "Normal curve of trip times with the area above 40 minutes shaded")


def fig_real(sleep, missed):
    W, H = 760, 330
    out = []
    for i, (v, lo, w, k, hi, name, xl, ticks, llo) in enumerate((
            (sleep, 4.5, 0.5, 13, 11, "Average nightly sleep: close to normal", "Hours", range(5, 12), 4.5),
            (missed, 0, 1, 21, 21, "Classes missed: nothing like normal", "Classes missed in a semester", range(0, 21, 5), -8))):
        edges, cnt = bins(v, lo - (0.5 if i else 0), w, k)
        share = [c / len(v) / w for c in cnt]
        x0 = 30 + i * 375
        p = Panel(x0, x0 + 340, 60, 255, llo, hi, max(share) * 1.08)
        p.bars(edges, share, BLUE, 0.65)
        p.curve(NormalDist(mean(v), sd(v)), ORANGE, 3)
        p.axis(ticks if not i else [-5, 0, 5, 10, 15, 20], xl, lambda t: f(t, 0))
        p.out.append(text(x0 + 170, 28, name, 15, weight=700))
        if i:
            p.out.append(line(p.sx(-0.5), p.yt + 40, p.sx(-0.5), p.yb, INK, 1.5, "5 4"))
            p.out.append(text(p.sx(4), p.yt + 70, "The curve expects", 13, "start", 700, ORANGE))
            p.out.append(text(p.sx(4), p.yt + 87, "students below zero", 13, "start", 700, ORANGE))
        out += p.out
    return doc(W, H, out, "Histograms of nightly sleep and classes missed, each with a normal curve drawn on top")


def variables(data):
    s = data["sleep"]
    v, miss = col(s, "AverageSleep"), col(s, "ClassesMissed")
    m, d, n = mean(v), sd(v), len(v)
    D = NormalDist(m, d)
    mm, ms = mean(miss), sd(miss)
    M = NormalDist(mm, ms)
    # hand-worked teaching numbers typed in the chapter
    assert f"{100 * (1 - BUS.cdf(40)):.2f}" == "15.87" and f"{100 * (1 - BUS.cdf(45)):.2f}" == "2.28"
    assert f"{BUS.inv_cdf(0.95):.2f}" == "43.22" and f"{100*(BUS.cdf(45)-BUS.cdf(30)):.2f}" == "81.86"
    assert (82 - 76) / 8 == 0.75 and (78 - 66) / 10 == 1.2
    assert (16 - 10) / 3 == 2 and (16 - 14) / 2.5 == 0.8
    assert f"{100*N01.cdf(0.8):.0f}" == "79" and f"{100*N01.cdf(2):.0f}" == "98"
    assert f"{100*(N01.cdf(1)-N01.cdf(-1)):.1f}" == "68.3" and f"{100*(N01.cdf(2)-N01.cdf(-2)):.1f}" == "95.4"
    assert f"{100*(N01.cdf(1.96)-N01.cdf(-1.96)):.1f}" == "95.0"
    assert f"{BUS.cdf(28):.4f}" == "0.0808" and (28 - 35) / 5 == -1.4
    within = {str(k): pct(sum(abs(x - m) <= k * d for x in v) / n) for k in (1, 2, 3)}
    ml = {str(k): pct(sum(abs(x - mm) <= k * ms for x in miss) / n) for k in (1, 2, 3)}
    c = letter(data["sleep_columns"], "AverageSleep")
    last = len(s) + 1
    save("08-rule.svg", fig_rule())
    save("08-family.svg", fig_family())
    save("08-late.svg", fig_late())
    save("08-real.svg", fig_real(v, miss))
    under7, under6 = sum(x < 7 for x in v), sum(x < 6 for x in v)
    over9 = sum(x > 9 for x in v)
    r = f"{c}2:{c}{last}"
    return {
        "sleep": {"n": str(n), "mean": f(m), "sd": f(d), "median": f(sorted(v)[n // 2]), "z7": f((7 - m) / d),
                  "z6": f((6 - m) / d), "z9": f((9 - m) / d),
                  "lo1": f(m - d), "hi1": f(m + d), "lo2": f(m - 2 * d), "hi2": f(m + 2 * d), "lo3": f(m - 3*d), "hi3": f(m + 3*d),
                  "model7": pct(D.cdf(7)), "real7": pct(under7 / n), "count7": str(under7),
                  "model6": pct(D.cdf(6)), "real6": pct(under6 / n), "count6": str(under6),
                  "model9": pct(1 - D.cdf(9)), "real9": pct(over9 / n), "count9": str(over9),
                  "top10": f(D.inv_cdf(0.9)), "w1": within["1"], "w2": within["2"], "w3": within["3"]},
        "missed": {"mean": f(mm), "sd": f(ms), "median": f(sorted(miss)[n // 2], 0), "max": f(max(miss), 0), "neg": pct(M.cdf(0)), "w1": ml["1"],
                   "zero": pct(sum(x == 0 for x in miss) / n), "w2": ml["2"]},
        "col": c,
        "x": {"mean": f"=AVERAGE({r})", "sd": f"=STDEV.S({r})", "z": f"=STANDARDIZE(7,{m:.2f},{d:.2f})",
              "below": f"=NORM.DIST(7,{m:.2f},{d:.2f},TRUE)", "count": f"=COUNTIF({r},&quot;&lt;7&quot;)/COUNT({r})"},
        "typed_below": pct(NormalDist(round(m, 2), round(d, 2)).cdf(7)),
        "typed_z": f((7 - round(m, 2)) / round(d, 2)),
    }


def _check_practice():
    """Typed answers in exercises/08-*.qmd (hand-worked examples, not dataset numbers)."""
    from statistics import NormalDist
    n, c = NormalDist(), NormalDist(4, 0.8)
    assert abs(c.zscore(5.2) - 1.5) < 1e-9 and abs(c.zscore(2.4) + 2) < 1e-9
    assert round(100 * c.cdf(3), 1) == 10.6 == round(100 * (1 - c.cdf(5)), 1)
    assert round(100 * (c.cdf(5) - c.cdf(3)), 1) == 78.9 and round(c.inv_cdf(0.9), 2) == 5.03
    assert round(200 * n.cdf(-1.5), 1) == 13.4 and round(100 * n.cdf(-95 / 90)) == 15


_check_practice()
