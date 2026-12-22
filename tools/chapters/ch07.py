"""Numbers and figures for chapters/07-hypothesis.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403


def two_groups(rows, group, val):
    a = col(rows, val, lambda r: r[group] == "1")
    b = col(rows, val, lambda r: r[group] == "0")
    return a, b


def fig_directions():
    W, H = 720, 330
    x0, xm, x1 = 60, 360, 660
    out = [text(xm, 26, "What each hypothesis says about the population difference", 16, weight=700)]
    rows = [("Null hypothesis", "the difference is exactly 0", BLUE, "dot"),
            ("Non-directional research hypothesis", "the difference is not 0, either way", ORANGE, "both"),
            ("Directional research hypothesis", "early-class students sleep less", PLUM, "left")]
    for i, (name, desc, c, kind) in enumerate(rows):
        y = 92 + i * 78
        out.append(text(x0, y - 24, f'<tspan font-weight="700">{name}:</tspan> {desc}', 14, "start"))
        out.append(line(x0, y, x1, y, GRID, 4))
        if kind in ("both", "left"):
            out.append(line(x0 + 10, y, xm - 11, y, c, 10))
            out.append(f'<polygon points="{x0 - 6},{y} {x0 + 14},{y - 11} {x0 + 14},{y + 11}" fill="{c}"/>')
        if kind == "both":
            out.append(line(xm + 11, y, x1 - 10, y, c, 10))
            out.append(f'<polygon points="{x1 + 6},{y} {x1 - 14},{y - 11} {x1 - 14},{y + 11}" fill="{c}"/>')
        fill = c if kind == "dot" else "#ffffff"
        out.append(f'<circle cx="{xm}" cy="{y}" r="9" fill="{fill}" stroke="{c}" stroke-width="3"/>')
    y = 278
    out.append(line(x0, y, x1, y, INK, 1.5))
    out.append(line(xm, y - 6, xm, y + 6, INK, 2))
    out.append(text(xm, y + 23, "0 (no difference)", 13, weight=700))
    out.append(text(x0, y + 23, "Early class: less sleep", 13, "start"))
    out.append(text(x1, y + 23, "Early class: more sleep", 13, "end"))
    return doc(W, H, out, "The null, non-directional and directional hypotheses on a line of possible differences")


def fig_groups(early, none):
    W, H = 720, 400
    out = [text(W / 2, 26, "Average nightly sleep, by whether the student has an early class", 16, weight=700)]
    for i, (v, name, c) in enumerate(((none, "No early class", BLUE), (early, "At least one early class", ORANGE))):
        edges, cnt = bins(v, 4.5, 0.5, 13)
        share = [100 * k / len(v) for k in cnt]
        p = Panel(70, 690, 62 + i * 165, 185 + i * 165, 4.5, 11, 34)
        p.bars(edges, share, c, 0.7)
        p.axis(range(5, 12), "Hours of sleep on an average night" if i else None)
        m = mean(v)
        p.out.append(line(p.sx(m), p.yt - 8, p.sx(m), p.yb, INK, 3))
        p.out.append(text(p.sx(m) + 8, p.yt + 4, f"mean {m:.2f}", 14, "start", 700))
        p.out.append(text(p.x0 + 4, p.yt + 4, f"{name} (n = {len(v)})", 14, "start", 700))
        p.out.append(text(28, (p.yt + p.yb) / 2, "% of group", 12, rotate=-90, fill=MUTED))
        out += p.out
    return doc(W, H, out, "Two histograms of nightly sleep: students with and without an early class")


def variables(data):
    s = data["sleep"]
    early, none = two_groups(s, "EarlyClass", "AverageSleep")
    d = mean(early) - mean(none)
    night, no_night = two_groups(s, "AllNighter", "GPA")
    save("07-directions.svg", fig_directions())
    save("07-early-class.svg", fig_groups(early, none))
    cols = data["sleep_columns"]
    last = len(s) + 1
    c1, c2 = letter(cols, "EarlyClass"), letter(cols, "AverageSleep")
    g = letter(cols, "GPA")
    a = letter(cols, "AllNighter")
    r = lambda c: f"{c}2:{c}{last}"
    assert d < 0
    overlap = 100 * sum(1 for x in early if x > mean(none)) / len(early)
    return {
        "early": {"n": str(len(early)), "mean": f(mean(early)), "sd": f(sd(early))},
        "none": {"n": str(len(none)), "mean": f(mean(none)), "sd": f(sd(none))},
        "diff": f(d), "diff_abs": f(abs(d)), "diff_min": f(abs(d) * 60, 0),
        "early_above": f(overlap, 0),
        "night": {"n1": str(len(night)), "n0": str(len(no_night)), "m1": f(mean(night)), "m0": f(mean(no_night)),
                  "gap": f(abs(mean(night) - mean(no_night)))},
        "col": {"early": c1, "sleep": c2, "gpa": g, "night": a},
        "x": {"avg1": f"=AVERAGEIF({r(c1)},1,{r(c2)})", "avg0": f"=AVERAGEIF({r(c1)},0,{r(c2)})",
              "n1": f"=COUNTIF({r(c1)},1)", "n0": f"=COUNTIF({r(c1)},0)",
              "g1": f"=AVERAGEIF({r(a)},1,{r(g)})", "g0": f"=AVERAGEIF({r(a)},0,{r(g)})"},
    }
