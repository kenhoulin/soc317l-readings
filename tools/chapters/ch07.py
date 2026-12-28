"""Numbers and figures for chapters/07-hypothesis.qmd and its practice set. Summaries only."""
import statistics as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit2_plot import *  # noqa: E402,F403

CUT, WIDTH = 120, 10  # histogram: 10-day bins below CUT days, then one bar for CUT days or more


def shares(v):
    """Percent of the group in each 10-day bin below CUT, then the percent at CUT or more."""
    edges, cnt = bins([x for x in v if x < CUT], 0, WIDTH, CUT // WIDTH)
    return edges, [100 * k / len(v) for k in cnt], 100 * sum(x >= CUT for x in v) / len(v)


def fig_directions():
    W, H = 720, 330
    x0, xm, x1 = 60, 360, 660
    out = [text(xm, 26, "What each hypothesis says about the population difference", 16, weight=700)]
    rows = [("Null hypothesis", "the difference is exactly 0", BLUE, "dot"),
            ("Non-directional research hypothesis", "the difference is not 0, either way", ORANGE, "both"),
            ("Directional research hypothesis", "black dogs wait longer", PLUM, "right")]
    for i, (name, desc, c, kind) in enumerate(rows):
        y = 92 + i * 78
        out.append(text(x0, y - 24, f'<tspan font-weight="700">{name}:</tspan> {desc}', 14, "start"))
        out.append(line(x0, y, x1, y, GRID, 4))
        if kind == "both":
            out.append(line(x0 + 10, y, xm - 11, y, c, 10))
            out.append(f'<polygon points="{x0 - 6},{y} {x0 + 14},{y - 11} {x0 + 14},{y + 11}" fill="{c}"/>')
        if kind in ("both", "right"):
            out.append(line(xm + 11, y, x1 - 10, y, c, 10))
            out.append(f'<polygon points="{x1 + 6},{y} {x1 - 14},{y - 11} {x1 - 14},{y + 11}" fill="{c}"/>')
        fill = c if kind == "dot" else "#ffffff"
        out.append(f'<circle cx="{xm}" cy="{y}" r="9" fill="{fill}" stroke="{c}" stroke-width="3"/>')
    y = 278
    out.append(line(x0, y, x1, y, INK, 1.5))
    out.append(line(xm, y - 6, xm, y + 6, INK, 2))
    out.append(text(xm, y + 23, "0 (no difference)", 13, weight=700))
    out.append(text(x0, y + 23, "Black dogs: fewer days", 13, "start"))
    out.append(text(x1, y + 23, "Black dogs: more days", 13, "end"))
    return doc(W, H, out, "The null, non-directional and directional hypotheses on a line of possible differences")


def fig_groups(black, other):
    W, H = 720, 400
    out = [text(W / 2, 26, "Days from arrival to adoption, black dogs and other dogs", 16, weight=700)]
    top = max(max(shares(v)[1] + [shares(v)[2]]) for v in (black, other)) * 1.12
    for i, (v, name, c) in enumerate(((other, "Other dogs", BLUE), (black, "Black dogs", ORANGE))):
        edges, share, over = shares(v)
        p = Panel(70, 590, 62 + i * 165, 185 + i * 165, 0, CUT, top)
        for t in (10, 20, 30):   # percent scale
            if t < top:
                p.out += [line(p.x0, p.sy(t), 685, p.sy(t), GRID, 1), text(p.x0 - 8, p.sy(t) + 4, str(t), 12, "end", fill=MUTED)]
        p.bars(edges, share, c, 0.7)
        p.axis(range(0, CUT + 1, 20), "Days from arrival to adoption" if i else None)
        # the long tail, as one separate bar
        p.out.append(line(625, p.yb, 685, p.yb))
        p.out.append(rect(632, p.sy(over), 46, p.yb - p.sy(over), c, 0.7))
        p.out.append(text(655, p.yb + 19, f"{CUT}+", 13))
        m = mean(v)
        p.out.append(line(p.sx(m), p.yt + 14, p.sx(m), p.yb, INK, 3))
        p.out.append(text(p.sx(m) + 8, p.yt + 28, f"mean {f(m, 1)} days", 14, "start", 700))
        p.out.append(text(590, p.yt + 4, f"{name} (n = {len(v):,})", 14, "end", 700))
        p.out.append(text(28, (p.yt + p.yb) / 2, "% of group", 12, rotate=-90, fill=MUTED))
        out += p.out
    return doc(W, H, out, "Two histograms of days from arrival to adoption: black dogs and other dogs")


def variables(data):
    s = data["dogs"]
    black = col(s, "DaysInShelter", lambda r: r["BlackCoat"] == "Yes")
    other = col(s, "DaysInShelter", lambda r: r["BlackCoat"] == "No")
    assert len(black) + len(other) == len(s)
    d = mean(black) - mean(other)
    pets = data["pets"]
    dog = col(pets, "DaysInShelter", lambda r: r["Species"] == "Dog")
    cat = col(pets, "DaysInShelter", lambda r: r["Species"] == "Cat")
    save("07-directions.svg", fig_directions())
    save("07-black-dogs.svg", fig_groups(black, other))
    cols = data["dogs_columns"]
    last = len(s) + 1
    c1, c2 = letter(cols, "BlackCoat"), letter(cols, "DaysInShelter")
    r = lambda c: f"{c}2:{c}{last}"
    within = lambda v, k: 100 * sum(x <= k for x in v) / len(v)
    age_b = mean(col(s, "AgeYears", lambda r: r["BlackCoat"] == "Yes"))
    age_o = mean(col(s, "AgeYears", lambda r: r["BlackCoat"] == "No"))
    # claims made in words
    assert d < 0 and 3.5 < abs(d) < 5.5                      # black dogs waited a few days LESS
    assert st.median(black) == st.median(other)              # "the same median"
    assert abs(within(black, 30) - within(other, 30)) < 3    # "nearly the same"
    (_, sb, ob), (_, so, oo) = shares(black), shares(other)
    assert max(abs(a - b) for a, b in zip(sb + [ob], so + [oo])) < 4   # the histograms overlap closely
    assert mean(black) > 1.5 * st.median(black) and mean(other) > 1.5 * st.median(other)  # skewed
    assert age_b < age_o and mean(dog) > mean(cat) and len(dog) == len(cat) == 500
    # Section 5 uses the small file adopted-dogs-small.xlsx (150 rows at most).
    ss, sc = data["dogs_s"], data["dogs_s_columns"]
    sb, so = (col(ss, "DaysInShelter", lambda r, k=k: r["BlackCoat"] == k) for k in ("Yes", "No"))
    q = lambda c: f"{letter(sc, c)}2:{letter(sc, c)}{len(ss) + 1}"
    assert len(sb) + len(so) == len(ss) <= 150 and (letter(sc, "BlackCoat"), letter(sc, "DaysInShelter")) == (c1, c2)
    assert mean(sb) < mean(so)   # prose: in the small file too, black dogs waited less
    small = {"n": str(len(ss)), "last": str(len(ss) + 1), "black_mean": f(mean(sb), 1), "other_mean": f(mean(so), 1),
             "black_n": str(len(sb)), "other_n": str(len(so)), "diff_abs": f(abs(mean(sb) - mean(so)), 1),
             "x": {"avg1": f'=AVERAGEIF({q("BlackCoat")},&quot;Yes&quot;,{q("DaysInShelter")})',
                   "avg0": f'=AVERAGEIF({q("BlackCoat")},&quot;No&quot;,{q("DaysInShelter")})',
                   "n1": f'=COUNTIF({q("BlackCoat")},&quot;Yes&quot;)', "n0": f'=COUNTIF({q("BlackCoat")},&quot;No&quot;)'}}
    g = lambda v: {"n": f"{len(v):,}", "mean": f(mean(v), 1), "median": f(st.median(v), 0), "sd": f(sd(v), 1),
                   "within30": f(within(v, 30), 0), "over": f(shares(v)[2], 0)}
    return {
        "black": dict(g(black), age=f(age_b, 1)), "other": dict(g(other), age=f(age_o, 1)),
        "diff_abs": f(abs(d), 1),
        "all_mean": f(mean(col(s, "DaysInShelter")), 1),
        "cut": str(CUT), "width": str(WIDTH),
        "dog": g(dog), "cat": g(cat), "pet_gap": f(mean(dog) - mean(cat), 1),
        "col": {"black": c1, "days": c2},
        "sm": small,
        "x": {"avg1": f'=AVERAGEIF({r(c1)},&quot;Yes&quot;,{r(c2)})', "avg0": f'=AVERAGEIF({r(c1)},&quot;No&quot;,{r(c2)})',
              "n1": f'=COUNTIF({r(c1)},&quot;Yes&quot;)', "n0": f'=COUNTIF({r(c1)},&quot;No&quot;)'},
    }
