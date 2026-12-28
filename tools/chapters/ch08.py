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


def fig_real(temp, evict):
    W, H = 760, 330
    out = []
    for i, (v, lo, w, k, hi, name, xl, ticks, llo) in enumerate((
            (temp, 108, 1, 18, 130, "Hottest surface temperature: roughly normal", "Degrees Fahrenheit", range(106, 131, 6), 106),
            (evict, 0, 2, 31, 64, "Eviction filings: nothing like normal", "Filings per 100 renter homes", range(-20, 61, 20), -22))):
        edges, cnt = bins(v, lo, w, k)
        share = [c / len(v) / w for c in cnt]
        x0 = 30 + i * 375
        p = Panel(x0, x0 + 340, 60, 255, llo, hi, max(share) * 1.08)
        p.bars(edges, share, BLUE, 0.65)
        p.curve(NormalDist(mean(v), sd(v)), ORANGE, 3)
        p.axis(ticks, xl, lambda t: f(t, 0))
        p.out.append(text(x0 + 170, 28, name, 15, weight=700))
        if i:
            p.out.append(line(p.sx(0), p.yt + 40, p.sx(0), p.yb, INK, 1.5, "5 4"))
            p.out.append(text(p.sx(19), p.yt + 70, "The curve expects", 13, "start", 700, ORANGE))
            p.out.append(text(p.sx(19), p.yt + 87, "rates below zero", 13, "start", 700, ORANGE))
        out += p.out
    return doc(W, H, out, "Histograms of hottest surface temperature and eviction filing rate by census tract, each with a normal curve drawn on top")


def variables(data):
    s = data["hoods"]
    v, ev = col(s, "SurfaceTempF"), col(s, "EvictionRate")
    m, d, n = mean(v), sd(v), len(v)
    D = NormalDist(m, d)
    em, es, en = mean(ev), sd(ev), len(ev)
    E = NormalDist(em, es)
    med = sorted(v)[n // 2]
    emed = sorted(ev)[en // 2]
    # hand-worked teaching numbers typed in the chapter
    assert f"{100 * (1 - BUS.cdf(40)):.2f}" == "15.87" and f"{100 * (1 - BUS.cdf(45)):.2f}" == "2.28"
    assert f"{BUS.inv_cdf(0.95):.2f}" == "43.22" and f"{100*(BUS.cdf(45)-BUS.cdf(30)):.2f}" == "81.86"
    assert f"{100 * (1 - NormalDist(35, 10).cdf(40)):.1f}" == "30.9" and f"{100 * N01.cdf(-110 / 130):.0f}" == "20"
    assert (82 - 76) / 8 == 0.75 and (78 - 66) / 10 == 1.2
    assert (16 - 10) / 3 == 2 and (16 - 14) / 2.5 == 0.8
    assert f"{100*N01.cdf(0.8):.0f}" == "79" and f"{100*N01.cdf(2):.0f}" == "98"
    assert f"{100*(N01.cdf(1)-N01.cdf(-1)):.1f}" == "68.3" and f"{100*(N01.cdf(2)-N01.cdf(-2)):.1f}" == "95.4"
    assert f"{N01.inv_cdf(0.95):.3f}" == "1.645" and f"{N01.inv_cdf(0.9):.2f}" == "1.28"
    assert f"{100*(N01.cdf(1.96)-N01.cdf(-1.96)):.1f}" == "95.0"
    assert f"{BUS.cdf(28):.4f}" == "0.0808" and (28 - 35) / 5 == -1.4
    within = [sum(abs(x - m) <= k * d for x in v) / n for k in (1, 2, 3)]
    above = sum(x > 123 for x in v) / n
    below = sum(x < 113 for x in v) / n
    # claims the prose makes in words
    assert abs(m - med) < 0.2                                            # median nearly the mean
    assert within[0] < 0.68 and within[1] > 0.95 and within[2] > 0.997   # few short within 1 SD, a few over within 2
    assert all(abs(w - r) < 0.05 for w, r in zip(within, (0.68, 0.95, 0.997)))
    assert 1 < (123 - m) / d < 2 and -2 < (113 - m) / d < -1
    assert abs(above - (1 - D.cdf(123))) < 0.02                          # hot cutoff: curve and count agree
    assert 0.02 < below - D.cdf(113) < 0.045                             # cool end: curve misses by about 3 points
    assert m - min(v) > max(v) - m                                       # longer cool side
    assert es > em and emed < em and min(ev) == 0 and 0.2 < E.cdf(0) < 0.25   # "almost one tract in four"
    typed = 1 - NormalDist(round(m, 2), round(d, 2)).cdf(123)
    assert pct(typed) == pct(1 - D.cdf(123))                             # so "the value in Section 4" holds
    assert f(typed, 3) == f(1 - D.cdf(123), 3)                           # "the same to three decimals"
    assert pct(E.cdf(0), 0) == pct(NormalDist(round(em, 2), round(es, 2)).cdf(0), 0)   # "about 23 percent" from typed inputs too
    assert 0 < d - sd(v, True) < 0.01                                    # STDEV.S against STDEV.P
    save("08-rule.svg", fig_rule())
    save("08-family.svg", fig_family())
    save("08-late.svg", fig_late())
    save("08-real.svg", fig_real(v, ev))
    c = letter(data["hoods_columns"], "SurfaceTempF")
    r = f"{c}2:{c}{len(s) + 1}"
    # Section 5 uses the small file neighborhoods-small.xlsx (150 rows at most), a random sample of the tracts.
    hs = data["hoods_s"]
    sv = col(hs, "SurfaceTempF")
    sm_, sd_ = mean(sv), sd(sv)
    assert len(sv) == len(hs) <= 150 and letter(data["hoods_s_columns"], "SurfaceTempF") == c
    sr = f"{c}2:{c}{len(hs) + 1}"
    s_typed = 1 - NormalDist(float(f"{sm_:.2f}"), float(f"{sd_:.2f}")).cdf(123)
    s_real = sum(x > 123 for x in sv) / len(sv)
    assert f(s_typed, 3) == f(1 - NormalDist(sm_, sd_).cdf(123), 3)       # typing rounded numbers changes nothing at three decimals
    assert abs(s_typed - s_real) < 0.05 and s_real > 0                     # prose: the curve and the count roughly agree
    assert f(s_typed, 3) == f(s_real, 3) and f(s_typed, 4) != f(s_real, 4)   # prose: the same to three decimals, not to four
    small = {"typed_above_p4": f(s_typed, 4), "real_above_p4": f(s_real, 4), "n": str(len(hs)), "mean": f(sm_), "sd": f(sd_), "typed_above": pct(s_typed), "typed_above_p": f(s_typed, 3),
             "real_above": pct(s_real), "real_above_p": f(s_real, 3), "count_above": str(sum(x > 123 for x in sv)),
             "x": {"mean": f"=AVERAGE({sr})", "sd": f"=STDEV.S({sr})", "above": f"=1-NORM.DIST(123,{sm_:.2f},{sd_:.2f},TRUE)",
                   "count": f"=COUNTIF({sr},&quot;&gt;123&quot;)/COUNT({sr})"}}
    return {
        "sm": small,
        "temp": {"n": str(n), "mean": f(m), "sd": f(d), "median": f(med, 1), "z": f((123 - m) / d),
                 "lo1": f(m - d, 1), "hi1": f(m + d, 1), "lo2": f(m - 2 * d, 1), "hi2": f(m + 2 * d, 1),
                 "lo3": f(m - 3 * d, 1), "hi3": f(m + 3 * d, 1),
                 "model_above": pct(1 - D.cdf(123)), "real_above": pct(above), "real_above_p": f(above, 3), "count_above": str(sum(x > 123 for x in v)),
                 "model_below": pct(D.cdf(113)), "real_below": pct(below),
                 "w1": pct(within[0]), "w2": pct(within[1]), "w3": pct(within[2]).removesuffix(".0")},
        "evict": {"n": str(en), "mean": f(em), "sd": f(es), "median": f(emed, 1), "max": f(max(ev), 1), "neg": pct(E.cdf(0)), "neg0": pct(E.cdf(0), 0),
                  "zero": pct(sum(x == 0 for x in ev) / en)},
        "col": c,
        "x": {"mean": f"=AVERAGE({r})", "sd": f"=STDEV.S({r})",
              "above": f"=1-NORM.DIST(123,{m:.2f},{d:.2f},TRUE)", "count": f"=COUNTIF({r},&quot;&gt;123&quot;)/COUNT({r})"},
        "typed_above": pct(typed), "typed_above_p": f(typed, 3),
    }


def _check_practice():
    """Typed answers in exercises/08-*.qmd (hand-worked examples, not dataset numbers)."""
    from statistics import NormalDist
    n, c = NormalDist(), NormalDist(4, 0.8)
    assert abs(c.zscore(5.2) - 1.5) < 1e-9 and abs(c.zscore(2.4) + 2) < 1e-9
    assert round(100 * c.cdf(3), 1) == 10.6 == round(100 * (1 - c.cdf(5)), 1)
    assert round(100 * (c.cdf(5) - c.cdf(3)), 1) == 78.9 and round(c.inv_cdf(0.9), 2) == 5.03
    assert round(200 * n.cdf(-1.5), 1) == 13.4 and round(100 * n.cdf(-95 / 90)) == 15
    assert (1650 - 1500) / 300 == 0.5 and (1300 - 1000) / 150 == 2


_check_practice()
