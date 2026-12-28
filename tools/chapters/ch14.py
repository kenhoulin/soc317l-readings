"""Numbers and figures for chapters/14-effect-size.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403


def fig_ad():
    """The opening drawing: a phone with an advertisement for an imaginary study app."""
    W, H = 628, 470
    o = [rect(0, 0, 720, H, "#e9eef1"), f'<rect x="215" y="14" width="290" height="470" rx="34" fill="{INK}"/>',
         '<rect x="227" y="28" width="266" height="460" rx="22" fill="#ffffff"/>', f'<rect x="318" y="36" width="84" height="12" rx="6" fill="{INK}"/>',
         text(243, 72, "Sponsored", 13, "start", 400, MUTED), text(477, 72, "11:47 p.m.", 13, "end", 400, MUTED),
         f'<rect x="243" y="84" width="234" height="150" rx="12" fill="{BLUE}"/>']
    # a fox face, for the app's logo
    o += ['<path d="M322 112L338 142L322 170Z" fill="#ffffff"/>', '<path d="M398 112L382 142L398 170Z" fill="#ffffff"/>',
          '<path d="M322 134L398 134L360 192Z" fill="#ffffff"/>', circle(345, 150, 4, INK), circle(375, 150, 4, INK), circle(360, 186, 5, INK)]
    o += [text(360, 222, "FocusFox", 20, "middle", 700, "#ffffff"), text(360, 266, "STATISTICALLY PROVEN", 19, "middle", 800, ORANGE), text(360, 290, "to raise your exam scores", 17, "middle", 700),
          text(360, 318, "p &lt; 0.001", 22, "middle", 800, INK), f'<rect x="263" y="334" width="194" height="40" rx="20" fill="{GREEN}"/>', text(360, 360, "Start for $14.99 a month", 14, "middle", 700, "#ffffff"),
          *(text(360, 397 + 18 * i, t, 14, "middle", 400, MUTED) for i, t in enumerate(("20,000 students. Average score", "with the app: 80.6. Without: 80.0.", "Standard deviation: 12.")))]
    return doc(W, H, ['<g transform="translate(-46 0)">', *o, "</g>"], "Drawing of a phone with an ad for a study app")


def fig_overlap():
    W, H = 720, 420
    out = []
    for i, (d, name) in enumerate(((0.2, "small"), (0.5, "medium"), (0.8, "large"))):
        y = 20 + i * 130
        p = Panel(190, 690, y, y + 95, -3.2, 4, 0.42)
        g1, g2 = NormalDist(0, 1), NormalDist(d, 1)
        shade(p, lambda v: min(g1.pdf(v), g2.pdf(v)), -3.2, 4, MUTED, 0.22)
        curve(p, g1.pdf, BLUE, 3)
        curve(p, g2.pdf, ORANGE, 3, "8 5")
        p.out += [line(190, p.yb, 690, p.yb), line(p.sx(0), p.sy(0.3989), p.sx(0), p.yb, BLUE, 2), line(p.sx(d), p.sy(0.3989), p.sx(d), p.yb, ORANGE, 2, "4 3"),
                  text(20, y + 45, f"d = {d}", 20, "start", 700), text(20, y + 68, name, 15, "start"), text(20, y + 91, f"overlap {100 * 2 * N01.cdf(-d / 2):.0f}%", 15, "start", 600, MUTED)]
        out += p.out
    out.append(text(440, 408, "Each curve is one group of people. The vertical lines are the two means.", 14, "middle", 400, MUTED))
    return doc(W, H, out, "Two groups with a small, a medium and a large difference")


def fig_results(rows):
    W, H = 720, 330
    x0, x1 = 300, 690
    X = lambda v: x0 + (x1 - x0) * v / 2
    o = []
    for v, n in ((0.2, "small"), (0.5, "medium"), (0.8, "large")):
        o += [line(X(v), 34, X(v), 285, GRID, 2, "5 4"), text(X(v), 24, n, 13, "middle", 600, MUTED)]
    for i, (name, d, p) in enumerate(rows):
        y = 48 + i * 47
        sig = p < 0.05
        o += [text(x0 - 12, y + 19, name, 14, "end", 600), f'<rect x="{x0}" y="{y}" width="{max(X(d) - x0, 2):.1f}" height="28" fill="{BLUE if sig else "#ffffff"}" stroke="{BLUE}" stroke-width="2"{"" if sig else " stroke-dasharray=&quot;5 3&quot;".replace("&quot;", chr(34))}/>',
              halo(X(d) + 8, y + 19, f"{d:.2f}, p {'&lt; 0.001' if p < .001 else f'= {p:.3f}'}{'' if sig else ' (not significant)'}", 14, "start")]
    o += [line(x0, 285, x1, 285), line(x0, 34, x0, 285)]
    for v in (0, 0.4, 0.8, 1.2, 1.6, 2.0):
        o += [line(X(v), 285, X(v), 290, INK, 1.5), text(X(v), 305, f"{v:.1f}", 13)]
    o.append(text((x0 + x1) / 2, 324, "Size of the difference, Cohen's d (minus signs left off)", 13))
    return doc(W, H, o, "Effect sizes of five results from earlier chapters")


def variables(data):
    pets = data["pets"]
    dog, cat = (col(pets, "DaysInShelter", lambda r, s=s: r["Species"] == s) for s in ("Dog", "Cat"))
    species = [r["Species"] for r in pets]
    assert species == ["Cat"] * 500 + ["Dog"] * 500
    dc = t_two(dog, cat)
    s = data["daysample"]
    wk, we = (lambda r: r["DayType"] == "Weekday"), (lambda r: r["DayType"] == "Weekend")
    mi, tr = (t_two(col(s, v, wk), col(s, v, we)) for v in ("MeanMinutes", "Trips"))
    so = t_one(col(data["food"], "Score", lambda r: r["ZIP"] == "78704"), 90)
    prev, late = col(data["pairs"], "PreviousScore"), col(data["pairs"], "LatestScore")
    al = t_one([b - a for a, b in zip(prev, late)])
    # claims in words
    assert abs(dc["sp"] - math.sqrt((dc["s1"] ** 2 + dc["s2"] ** 2) / 2)) < 1e-9
    assert abs(dc["t"] - dc["d"] * math.sqrt(500 / 2)) < 1e-9 and 0.2 < dc["d"] < 0.5
    assert abs(mi["d"]) > 0.8 and 0.5 < tr["d"] < 0.8 and tr["p"] > 0.05 and 0 < -so["d"] < 0.2 and so["p"] < 0.05 and -al["d"] < 0.06 and al["p"] < 0.001
    assert abs(tr["d"]) > abs(dc["d"]) and dc["p"] < 0.001
    up = sum(b > a for a, b in zip(prev, late))
    down = sum(b < a for a, b in zip(prev, late))
    save("14-ad.svg", fig_ad())
    save("14-overlap.svg", fig_overlap())
    save("14-results.svg", fig_results([("Bike trip length, by type of day", abs(mi["d"]), mi["p"]), ("Bike trips per day, by type of day", abs(tr["d"]), tr["p"]),
                                        ("Shelter days, dogs and cats", dc["d"], dc["p"]), ("South Austin (78704) scores and 90", abs(so["d"]), so["p"]), ("Latest and previous scores", abs(al["d"]), al["p"])]))
    # typed: the app (gap 0.6, SD 12) with 50, 500 and 10,000 per group
    app = lambda n: t_summary(80.6, 12, n, 80.0, 12, n)
    assert f"{app(50)['p']:.3f}" == "0.803" and f"{app(500)['p']:.3f}" == "0.429" and app(10000)["p"] < 0.001 and f"{app(10000)['d']:.2f}" == "0.05"
    assert f"{app(50)['se']:.2f}" == "2.40" and f"{app(500)['se']:.2f}" == "0.76" and f"{app(10000)['se']:.2f}" == "0.17"
    assert f"{app(50)['t']:.2f}" == "0.25" and f"{app(500)['t']:.2f}" == "0.79" and f"{app(10000)['t']:.2f}" == "3.54"
    sup = lambda d: 100 * N01.cdf(d / math.sqrt(2))
    ov = lambda d: 100 * 2 * N01.cdf(-d / 2)
    assert [f"{ov(d):.0f}" for d in (.2, .5, .8)] == ["92", "80", "69"] and [f"{sup(d):.0f}" for d in (.2, .5, .8, .05)] == ["56", "64", "71", "51"]
    # typed: tutoring example: 84 and 78, SDs 12 and 12, then SDs 6 and 6
    assert 6 / 12 == 0.5 and 6 / 6 == 1
    # typed: t = d * sqrt(n/2): d = 0.2 with 50 and with 800 per group
    assert 0.2 * math.sqrt(50 / 2) == 1 and abs(0.2 * math.sqrt(800 / 2) - 4) < 1e-12 and f"{t2(1, 98):.2f}" == "0.32"
    # typed: widget prompts
    wp = lambda d, n: t2(d * math.sqrt(n / 2), 2 * n - 2)
    assert f"{wp(.1, 100):.3f}" == "0.480" and 0.025 < wp(.1, 1000) < 0.0265 and wp(.1, 10000) < 0.001 and wp(.1, 500) > 0.05 and f"{wp(.8, 10):.3f}" == "0.090" and wp(.8, 25) < 0.05
    assert f"{ov(.1):.0f}" == "96" and f"{sup(.1):.0f}" == "53" and f"{ov(2):.0f}" == "32"
    assert f"{dc['p']:.2E}" == "9.19E-07" and wp(.8, 10) > 0.05 and f"{4 / 10:.1f}" == "0.4" and f"{10 * math.sqrt(2 / 100):.2f}" == "1.41" and f"{4 / math.sqrt(2):.2f}" == "2.83"
    # Rosenthal (1990): the aspirin study's preliminary counts
    assert 11037 + 11034 == 22071 and 189 - 104 == 85 and f"{1000 * 104 / 11037:.0f}" == "9" and f"{1000 * 189 / 11034:.0f}" == "17" and f"{.034 ** 2:.4f}" in ("0.0011", "0.0012")
    pc = data["pets_columns"]
    c = letter(pc, "DaysInShelter")
    ca, do = f"{c}2:{c}501", f"{c}502:{c}1001"
    dd = pack_t(dc, 1)
    dd.update(gap2=f(dc["gap"]), per100=f"{round(dc['gap']) * 100:,}", v1=f"{float(f(dc['s1'], 1)) ** 2:,.1f}", v2=f"{float(f(dc['s2'], 1)) ** 2:,.1f}", sp1=f(dc["sp"], 1),
              sup=f(100 * mean([(a > b) + 0.5 * (a == b) for a in dog for b in cat]), 0))
    # Section 5 uses the small file pets-small.xlsx: 75 cats (rows 2 to 76), then 75 dogs (rows 77 to 151).
    ps = data["pets_s"]
    assert [r["Species"] for r in ps] == ["Cat"] * 75 + ["Dog"] * 75 and letter(data["pets_s_columns"], "DaysInShelter") == c
    sdog, scat = (col(ps, "DaysInShelter", lambda r, s=s: r["Species"] == s) for s in ("Dog", "Cat"))
    sdc = t_two(sdog, scat)
    # prose: nearly the same d as with 500 and 500, and a p-value that is no longer below 0.001
    assert abs(sdc["d"] - dc["d"]) < 0.1 and 0.001 < sdc["p"] < 0.05 and sdc["gap"] > 0
    sca, sdo = f"{c}2:{c}76", f"{c}77:{c}151"
    small = dict(pack_t(sdc, 1), sp1=f(sdc["sp"], 1), p3=f(sdc["p"], 3), per=str(len(sdog)),
                 x={"m1": f"=AVERAGE({sdo})", "m2": f"=AVERAGE({sca})", "s1": f"=STDEV.S({sdo})", "s2": f"=STDEV.S({sca})", "t": f"=T.TEST({sdo},{sca},2,2)"})
    # the paired change measured against the spread of the scores themselves
    dsc = al["m"] / math.sqrt((sd(prev) ** 2 + sd(late) ** 2) / 2)
    assert f"{abs(dsc):.2f}" == "0.04"
    return {"sm": small, "dc": dd, "mi": pack_t(mi, 1), "tr": pack_t(tr, 0), "so": dict(pack_1(so), mabs2=f(90 - so["m"])),
            "al": dict(pack_1(al), before=f(mean(prev)), after=f(mean(late)), absdsc=f(abs(dsc)), up=f"{up:,}", down=f"{down:,}"),
            "col": c, "speccol": letter(pc, "Species"),
            "x": {"m1": f"=AVERAGE({do})", "m2": f"=AVERAGE({ca})", "s1": f"=STDEV.S({do})", "s2": f"=STDEV.S({ca})", "t": f"=T.TEST({do},{ca},2,2)"}}


def _check_practice():
    """Typed answers in exercises/14-*.qmd (hand-worked examples, not dataset numbers)."""
    r = round
    assert r((3.1 - 3.0) / 0.5, 2) == 0.2 and r(math.sqrt((36 + 64) / 2), 2) == 7.07 and r(3 / 7.07, 2) == 0.42
    assert r(0.2 * math.sqrt(200 / 2), 6) == 2 and r(1200 / 15000, 2) == 0.08 and (88 - 90) / 8 == -0.25
    assert t2(2, 398) < 0.05 and r(0.5 * math.sqrt(18 / 2), 6) == 1.5 and t2(1.5, 34) > 0.05 and r(t2(1.5, 34) / 2, 3) == 0.071 and r(t2(2, 398), 3) == 0.046


_check_practice()
