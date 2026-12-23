"""Numbers and figures for chapters/15-anova.qmd and its practice set. Summaries only."""
import random
import sys
from decimal import Decimal
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403

NAMES = {"PitBull": ("Pit bull", "American Pit Bull Terrier"), "Chihuahua": ("Chihuahua", "Chihuahua - Smooth"),
         "GermanShepherd": ("German shepherd", "German Shepherd"), "Labrador": ("Labrador", "Labrador Retriever")}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def fig_lease():
    """The opening drawing: a pet addendum to a lease."""
    W, H = 720, 460
    o = [rect(0, 0, W, H, "#e4ddd0"), f'<g transform="rotate(-2 360 240)"><rect x="118" y="22" width="484" height="470" fill="#ffffff" stroke="#b9b2a4" stroke-width="1.5"/>',
         text(146, 66, "PET ADDENDUM", 24, "start", 800), text(146, 90, "Attached to and made part of the lease", 14, "start", 400, MUTED), line(146, 104, 574, 104, INK, 1.5),
         text(146, 134, "Pets allowed: 2 at most. Weight limit: 50 pounds each.", 15, "start"), text(146, 160, "Pet rent: $30 a month. Deposit: $300.", 15, "start"),
         text(146, 196, "Restricted breeds, including any mix:", 16, "start", 700)]
    for i, t in enumerate(("Pit bull terrier, any type", "German shepherd", "Rottweiler", "Doberman pinscher")):
        y = 226 + i * 31
        o += [f'<rect x="150" y="{y - 13}" width="16" height="16" fill="none" stroke="{INK}" stroke-width="1.8"/>', line(153, y - 10, 163, y, INK, 2), line(163, y - 10, 153, y, INK, 2), text(178, y, t, 16, "start")]
    o += [f'<ellipse cx="262" cy="221" rx="126" ry="18" fill="none" stroke="{ORANGE}" stroke-width="3.5"/>', text(404, 227, "but look at him??", 18, "start", 700, ORANGE),
          text(146, 356, "Breed is decided by the property manager.", 15, "start"), line(146, 412, 350, 412, INK, 1.5), text(146, 431, "Resident signature", 13, "start", 400, MUTED),
          line(400, 412, 574, 412, INK, 1.5), text(400, 431, "Date", 13, "start", 400, MUTED), "</g>"]
    return doc(W, H, o, "Drawing of a pet addendum to an apartment lease")


def fig_between():
    """The three job-hours examples: same means (4, 8, 12), small and large spread inside the groups."""
    W, H = 720, 330
    out = []
    for k, (spread, title) in enumerate(((2, "Tight groups: F = 12"), (4, "Spread-out groups: F = 3"))):
        x0 = 62 + k * 350
        p = Plot(x0, x0 + 290, 50, 262, 0.4, 3.6, 0, 18)
        p.axes([1, 2, 3], range(0, 19, 4), None, "Hours of paid work a week" if k == 0 else None, lambda t: ("First-years", "Juniors", "Seniors")[t - 1])
        p.seg(0.4, 8, 3.6, 8, MUTED, 2, "6 4")
        for g, m in ((1, 4), (2, 8), (3, 12)):
            p.seg(g - 0.3, m, g + 0.3, m, ORANGE, 5)
            for j, v in enumerate((m - spread, m, m + spread)):
                p.dot(g, v, 7, BLUE, 0.8)
        p.out.append(text(x0 + 145, 32, title, 16, "middle", 700))
        out += p.out
    out.append(text(360, 316, "Thick lines are the group means. The dashed line is the mean of everyone.", 14, "middle", 400, MUTED))
    return doc(W, H, out, "The same three group means with little and with much spread inside the groups")


def fig_f(F):
    W, H = 720, 300
    p = Panel(40, 690, 30, 235, 0, 14, 0.78)
    d = lambda v: f_pdf(v, 3, 196)
    curve(p, d, BLUE, 3.5, k=700)
    c = f_crit(0.05, 3, 196)
    shade(p, d, c, 14, ORANGE, 0.75)
    p.out += [line(p.sx(c), p.sy(0.27), p.sx(c), p.yb, ORANGE, 2, "5 4"), text(p.sx(c) + 8, p.sy(0.25), f"5% of the area is beyond {c:.2f}", 15, "start", 700, ORANGE),
              line(p.sx(F), p.sy(0.13), p.sx(F), p.yb, INK, 3), text(p.sx(F), p.sy(0.15), f"our F: {F:.2f}", 16, "middle", 700)]
    p.axis(range(0, 15, 2), "F, if all four population means were equal")
    return doc(W, H, p.out, "The F curve with 3 and 196 degrees of freedom")


def fig_breeds(cols, G):
    W, H = 720, 380
    p = Panel(150, 690, 24, 315, -8, 640, 1)
    for i, (k, g) in enumerate(zip(cols, G)):
        y = 58 + i * 70
        p.out.append(line(p.sx(0), y, p.sx(640), y, GRID, 1))
        for x, o in zip(g, fan(g, (690 - 150) / 648, 6)):
            p.out.append(circle(p.sx(x), y + max(-28, min(28, o)), 3.6, BLUE, 0.6))
        m = mean(g)
        p.out += [line(p.sx(m), y - 27, p.sx(m), y + 27, ORANGE, 4), text(140, y + 5, NAMES[k][0], 15, "end", 700), halo(p.sx(m) + 7, y - 18, f"mean {m:.0f}", 14, "start", 700, "#8a3d00")]
    p.axis(range(0, 601, 100), "Days in the shelter before adoption")
    return doc(W, H, p.out, "Days in the shelter for 50 dogs of each of four breed labels")


def pack_f(r):
    return {"F": f(r["F"]), "p": pval(r["p"]), "df1": str(r["df1"]), "df2": f"{r['df2']:,}", "msb": f"{r['msb']:,.0f}", "msw": f"{r['msw']:,.0f}", "ssb": f"{r['ssb']:,.0f}", "ssw": f"{r['ssw']:,.0f}",
            "sst": f"{r['sst']:,.0f}", "crit": f(r["crit"]), "eta": f(100 * r["eta2"], 0), "eta2": f(r["eta2"]), "n": f"{r['n']:,}", "dft": f"{r['n'] - 1:,}", "k": str(r["k"]), "gm": f(r["gm"], 1)}


def variables(data):
    cols = data["breeds_columns"]
    assert cols == list(NAMES)
    G = [col(data["breeds"], k) for k in cols]
    r = anova(G)
    m, s = [mean(g) for g in G], [sd(g) for g in G]
    # equal group sizes: the two shortcuts taught in Section 3
    assert abs(r["msb"] - 50 * sd(m) ** 2) < 1e-6 and abs(r["msw"] - mean([v * v for v in s])) < 1e-6
    assert r["p"] < 0.001 and max(m) == m[0] and min(m) == m[1] and anova([[math.log(x + 1) for x in g] for g in G])["p"] < 0.001
    pairs = {(i, j): t_two(G[i], G[j]) for i, j in combinations(range(4), 2)}
    assert sum(q["p"] < 0.05 / 6 for q in pairs.values()) == 5 and [f"{q['pw']:.4f}" for q in pairs.values() if q["p"] < 0.05 / 6 < q["pw"]] == ["0.0086"]
    assert all(q["p"] < 0.05 / 6 for k, q in pairs.items() if k != (2, 3)) and pairs[(2, 3)]["p"] > 0.7 and all(q["pw"] < 0.05 for k, q in pairs.items() if k != (2, 3))
    full = anova([[float(d["DaysInShelter"]) for d in data["dogs"] if d["Breed"] == NAMES[k][1]] for k in cols])
    fm = [mean([float(d["DaysInShelter"]) for d in data["dogs"] if d["Breed"] == NAMES[k][1]]) for k in cols]
    assert full["p"] < 0.001 and full["eta2"] < r["eta2"] < 0.5 and fm[0] == max(fm) and fm[1] == min(fm)
    # typed: spot the mistake 4 (German shepherds are the next-longest group, pit bulls about twice as long)
    assert sorted(m)[-2] == m[2] and 1.9 < m[0] / m[2] < 2.2
    day = lambda v: [col(data["days"], v, lambda x, w=w: x["Weekday"] == w) for w in DAYS]
    tr, mi = anova(day("Trips")), anova(day("MeanMinutes"))
    assert tr["F"] < 1 and tr["p"] > 0.5 and 0.01 < mi["p"] < 0.05
    dm = [mean(v) for v in day("MeanMinutes")]
    assert dm[4] == max(dm) and dm[3] == sorted(dm)[-2]
    save("15-lease.svg", fig_lease())
    save("15-between.svg", fig_between())
    save("15-f.svg", fig_f(r["F"]))
    save("15-breeds.svg", fig_breeds(cols, G))
    # typed: false alarms in many t tests
    fa = lambda k: 100 * (1 - 0.95 ** k)
    assert [f"{fa(k):.0f}" for k in (3, 6, 10)] == ["14", "26", "40"] and 4 * 3 / 2 == 6 and 5 * 4 / 2 == 10
    # typed: three classes of students, 3 each: means 4, 8, 12
    a, b = anova([[2, 4, 6], [6, 8, 10], [10, 12, 14]]), anova([[0, 4, 8], [4, 8, 12], [8, 12, 16]])
    assert a["msb"] == 48 and a["msw"] == 4 and a["F"] == 12 and (a["df1"], a["df2"]) == (2, 6) and f"{a['p']:.3f}" == "0.008"
    assert b["msb"] == 48 and b["msw"] == 16 and b["F"] == 3 and f"{b['p']:.3f}" == "0.125"
    assert sd([4, 8, 12]) == 4 and f"{f_right(12, 2, 6):.3f}" == "0.008" and f"{0.05 / 6:.4f}" == "0.0083"
    # t squared equals F with two groups (chapter 13's weekdays and weekends)
    ds = data["daysample"]
    w1, w2 = (col(ds, "MeanMinutes", lambda x, d=d: x["DayType"] == d) for d in ("Weekday", "Weekend"))
    tt, ff = t_two(w1, w2), anova([w1, w2])
    assert abs(tt["t"] ** 2 - ff["F"]) < 1e-9 and abs(tt["p"] - ff["p"]) < 1e-12
    # typed: widget prompts: F = n g^2 / s^2
    wf = lambda n, g, s_: (n * g * g / s_ / s_, f_right(n * g * g / s_ / s_, 2, 3 * n - 3))
    assert f"{wf(10, 10, 15)[0]:.2f}" == "4.44" and 0.021 < wf(10, 10, 15)[1] < 0.022 and f"{wf(10, 10, 20)[0]:.2f}" == "2.50" and f"{wf(10, 10, 20)[1]:.3f}" == "0.101"
    assert f"{wf(50, 5, 15)[0]:.2f}" == "5.56" and wf(10, 5, 15)[1] > 0.05 > wf(50, 5, 15)[1]
    # Olson et al. (2015)
    assert round(100 * 25 / 120) == 21 and round(100 * 62 / 120) == 52
    out = {k.lower(): {"mean": f(mean(g), 1), "s": f(sd(g), 1), "var": f"{sd(g) ** 2:,.0f}", "max": f(max(g), 0), "med": f(median(g), 0), "full": f(q, 0), "col": letter(cols, k),
                       "fulln": str(sum(d["Breed"] == NAMES[k][1] for d in data["dogs"]))} for k, g, q in zip(cols, G, fm)}
    keys = ["ps", "pg", "pl", "cg", "cl", "gl"]
    order = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    out["pairs"] = {k: pval(pairs[o]["p"]) for k, o in zip(keys, order)}
    out["pairs"].update({k + "g": f(abs(pairs[o]["gap"]), 0) for k, o in zip(keys, order)})
    out["pairs"]["cgw"] = pval(pairs[(1, 2)]["pw"])
    out["f"] = dict(pack_f(r), sm=f(sd(m), 2), vm=f"{sd(m) ** 2:,.1f}", vm0=f"{sd(m) ** 2:,.0f}", pexcel=sci(r["p"], 3), pplain=f"{Decimal(format(r['p'], '.2e')):f}")
    out["full"] = pack_f(full)
    out["trips"], out["mins"] = pack_f(tr), pack_f(mi)
    out["tf"] = {"t": f(tt["t"]), "F": f(ff["F"])}
    for i, w in enumerate(DAYS):
        out["trips"][w[:3].lower()], out["mins"][w[:3].lower()] = f"{mean(day('Trips')[i]):,.0f}", f(dm[i], 1)
    R = [f"{letter(cols, k)}2:{letter(cols, k)}51" for k in cols]
    out["x"] = {"all": f"{letter(cols, cols[0])}1:{letter(cols, cols[-1])}51", "mean": f"=AVERAGE({R[0]})", "var": f"=VAR.S({R[0]})", "r1": R[0], "r4": R[3]}
    return out


def median(v):
    v = sorted(v)
    n = len(v)
    return (v[n // 2] + v[(n - 1) // 2]) / 2


def _check_practice():
    """Typed answers in exercises/15-*.qmd (hand-worked examples, not dataset numbers)."""
    # Q1 to Q7: four neighborhoods, 25 renters each, means 24, 28, 30, 34; every SD 10
    m = [24, 28, 30, 34]
    v = sd(m) ** 2
    assert abs(v - 17.3333) < 1e-3 and round(25 * v, 1) == 433.3 and round(25 * v / 100, 2) == 4.33 and 4 - 1 == 3 and 100 - 4 == 96
    assert 0.006 < f_right(4.333, 3, 96) < 0.007
    assert 6 * 5 / 2 == 15 and round(100 * (1 - 0.95 ** 15)) == 54
    # Q10: finish the table: SS 60 and 270, df 2 and 27
    assert 60 / 2 == 30 and 270 / 27 == 10 and 30 / 10 == 3 and f_right(3, 2, 27) > 0.05
    assert round(f_right(3, 2, 27), 3) == 0.067 and round(f_right(5.2, 2, 57), 3) == 0.008


_check_practice()
