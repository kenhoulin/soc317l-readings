"""Numbers and figures for chapters/19-chi-square.qmd and its practice set. Summaries only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PLAN = {"Definitely Yes": "Stay", "Maybe Yes": "Stay", "Unsure": "Unsure", "Maybe No": "Leave", "Definitely No": "Leave"}


def fig_days(obs, e):
    W, H = 720, 330
    p = Plot(70, 690, 24, 270, -0.6, 6.6, 0, 100)
    p.axes(range(7), range(0, 101, 20), None, "Trips in the sample", lambda i: DAYS[i], size=14)
    for i, o in enumerate(obs):
        x = p.sx(i) - 30
        p.out += [rect(x, p.sy(o), 60, p.yb - p.sy(o), BLUE, 0.8), halo(p.sx(i), p.sy(max(o, e)) - 9, str(o), 15)]
    p.seg(-0.6, e, 6.6, e, INK, 2.5, "7 5")
    p.out.append(text(690, 312, f"Dashed line: the {e:.1f} trips expected each day if all days were equal", 14, "end", 600))
    return doc(W, H, p.out, "Trips by day of the week in a random sample of 500")


def fig_curve(x, crit):
    W, H = 720, 300
    p = Panel(40, 690, 26, 235, 0, 24, 0.145)
    d = lambda v: chi_pdf(v, 6)
    curve(p, d, BLUE, 3.5)
    shade(p, d, x, 24, ORANGE, 0.35)
    shade(p, d, crit, 24, ORANGE, 0.75)
    p.out += [line(p.sx(x), p.sy(0.128), p.sx(x), p.yb, INK, 3), text(p.sx(x) + 8, p.sy(0.124), f"our sample: {x:.2f}", 16, "start", 700),
              text(p.sx(x) + 8, p.sy(0.124) + 21, f"{100 * chi_right(x, 6):.0f}% of the area is beyond it", 15, "start", 600, "#8a3d00"), line(p.sx(crit), p.sy(0.055), p.sx(crit), p.yb, ORANGE, 2, "5 4"),
              text(p.sx(crit) + 8, p.sy(0.05), f"5% is beyond {crit:.2f}", 15, "start", 600, "#8a3d00")]
    p.axis(range(0, 25, 4), "Chi-square, if every day were equally likely")
    return doc(W, H, p.out, "The chi-square curve with 6 degrees of freedom")


def fig_plans(C):
    W, H = 720, 270
    x0, x1 = 130, 690
    looks = (("Stay", BLUE, "#ffffff"), ("Unsure", "#d5dbe1", INK), ("Leave", "#8a3d00", "#ffffff"))
    o = []
    for i, (name, row) in enumerate((("Homeowners", C[0]), ("Renters", C[1]))):
        y, x, n = 58 + i * 82, x0, sum(row)
        o += [text(118, y + 26, name, 16, "end", 700), text(118, y + 45, f"{n} people", 13, "end", 400, MUTED)]
        for (lab, c, ink), v in zip(looks, row):
            w = (x1 - x0) * v / n
            # the pale "Unsure" segment gets an outline, so that it does not depend on its fill to be seen
            o.append(rect(x, y, w, 56, c, 1, "#7b8791" if lab == "Unsure" else "#ffffff"))
            share = f"{100 * v / n:.0f}%"
            # a segment too narrow for its label gets it above the right end of the bar
            o.append(text(x + w / 2, y + 34, share, 17, "middle", 700, ink) if w >= 64 else text(x1, y - 6, share, 17, "end", 700, INK))
            x += w
    lx = 200
    for (lab, c, _), full in zip(looks, ("Plans to stay in Austin", "Unsure", "Plans to leave")):
        o += [rect(lx, 22, 16, 16, c, 1, INK), text(lx + 23, 35, full, 14, "start")]
        lx += 60 + 8 * len(full)
    o.append(text(410, 246, "Percent of each group", 14))
    return doc(W, H, o, "Plans to stay in Austin, by housing")


def variables(data):
    t = data["trips"]
    obs = [sum(r["Weekday"] == d for r in t) for d in DAYS]
    q = chi_fit(obs)
    assert q["n"] == 500 and q["p"] > 0.05 and q["df"] == 6
    # typed: "The rounded pieces add up to 7.65", and =CHISQ.DIST.RT(14,3) for the class times
    assert f(sum(float(f(v)) for v in q["parts"])) == "7.65" and f"{chi_right(14, 3):.3f}" == "0.003"
    allt = [sum(int(float(r["Trips"])) for r in data["days"] if r["Weekday"] == d) for d in DAYS]
    nd = [sum(r["Weekday"] == d for r in data["days"]) for d in DAYS]
    per = [a / b for a, b in zip(allt, nd)]
    assert sum(allt) == data["trips_pop"]["n"] and sorted(per)[:2] == sorted(per[5:]) and chi_fit(allt)["p"] < 0.001 and min(nd) >= 37 and max(nd) <= 38
    M = data["music"]
    order = ("Stay", "Unsure", "Leave")
    C = [[sum(r["Housing"] == h and PLAN.get(r["StayInAustin"]) == p for r in M) for p in order] for h in ("Homeowner", "Renter")]
    c = chi_table(C)
    assert c["p"] < 0.001 and c["df"] == 2 and min(map(min, c["exp"])) > 5
    R = [[sum(r["Role"] == a and r["HealthInsurance"] == b for r in M) for b in ("Yes", "No")] for a in ("Creative", "Industry", "Venue")]
    k = chi_table(R)
    assert k["p"] > 0.5 and min(map(min, k["exp"])) > 5
    save("19-days.svg", fig_days(obs, q["exp"][0]))
    save("19-curve.svg", fig_curve(q["chi"], chi_crit(.05, 6)))
    save("19-plans.svg", fig_plans(C))
    # typed: 100 students choose a class time: 10, 35, 30, 25
    a = chi_fit([10, 35, 30, 25])
    assert a["exp"][0] == 25 and a["parts"] == [9, 4, 1, 0] and a["chi"] == 14 and f"{a['p']:.3f}" == "0.003" and f"{chi_fit([20, 27, 26, 27])['chi']:.2f}" == "1.36" and f"{chi_fit([20, 27, 26, 27])['p']:.2f}" == "0.71"
    # typed: 2 by 2: 60/40 and 40/60
    b = chi_table([[60, 40], [40, 60]])
    assert b["chi"] == 8 and b["df"] == 1 and f"{b['p']:.3f}" == "0.005" and b["exp"] == [[50, 50], [50, 50]]
    # typed: percentages used as counts (spot the mistake): 30 of 50 against 20 of 50, as counts and as percents
    d1, d2_ = chi_table([[30, 20], [20, 30]]), chi_table([[60, 40], [40, 60]])
    assert d1["chi"] == 4 and d2_["chi"] == 8
    # typed: widget prompts
    w = lambda r, h, n: chi_table([[round(n * r / 100), n - round(n * r / 100)], [round(n * h / 100), n - round(n * h / 100)]])
    assert f"{w(60, 50, 100)['chi']:.2f}" == "2.02" and f"{w(60, 50, 100)['p']:.3f}" == "0.155" and f"{w(60, 50, 400)['chi']:.2f}" == "8.08" and 0.004 <= w(60, 50, 400)["p"] < 0.005 and w(60, 50, 200)["p"] < 0.05
    assert f"{w(70, 50, 50)['p']:.3f}" == "0.041" and w(60, 60, 100)["chi"] == 0
    assert w(64, 50, 100)["p"] < 0.05 < w(63, 50, 100)["p"]
    # "in every age group from 25 up, homeowners are more likely to plan to stay"
    age = {}
    for key, g in (("a25", "25 to 39"), ("a40", "40 to 54"), ("a55", "55 to 64"), ("a65", "65 or more")):
        both = []
        for h in ("Homeowner", "Renter"):
            v = [PLAN[r["StayInAustin"]] for r in M if r["AgeGroup"] == g and r["Housing"] == h and r["StayInAustin"] in PLAN]
            assert len(v) >= 20
            both.append(100 * v.count("Stay") / len(v))
            small = len(v)   # renters, the second group
        assert both[0] - both[1] > 10
        age[key] = {"o": f"{both[0]:.0f}", "r": f"{both[1]:.0f}", "rn": str(small)}
    # typed: "only one of them owns a home"; the smallest group in the age table is renters 65 or older
    assert sum(r["AgeGroup"] == "18 to 24" and r["Housing"] == "Homeowner" and r["StayInAustin"] in PLAN for r in M) == 1
    assert min(int(a["rn"]) for a in age.values()) == int(age["a65"]["rn"])
    # typed: British inquiry, Titanic passengers: saved and lost by class
    ti = chi_table([[203, 325 - 203], [118, 285 - 118], [178, 706 - 178]])
    assert ti["n"] == 1316 and sum((203, 118, 178)) == 499 and [f"{100 * u / v:.0f}" for u, v in ((203, 325), (118, 285), (178, 706), (499, 1316))] == ["62", "41", "25", "38"] and ti["p"] < 0.001 and round(ti["chi"]) == 133
    # Weldon's dice: 26,306 throws of 12 dice
    assert 26306 * 12 == 315672 and f"{100 / 3:.2f}" == "33.33"
    # typed: critical values
    assert [f"{chi_crit(.05, v):.2f}" for v in (1, 2, 3, 6)] == ["3.84", "5.99", "7.81", "12.59"]
    mc, tc = data["music_columns"], data["trips_columns"]
    H, S, W = letter(mc, "Housing"), letter(mc, "StayInAustin"), letter(tc, "Weekday")
    n = len(M) + 1
    rng = lambda L, m: f"${L}$2:${L}${m}"
    cell = lambda h, w_: f'=COUNTIFS({rng(H, n)},&quot;{h}&quot;,{rng(S, n)},&quot;{w_}&quot;)'
    titanic = {k: pct(u / v, 0) for k, u, v in (("p1", 203, 325), ("p2", 118, 285), ("p3", 178, 706), ("all", 499, 1316))}
    titanic["chi"] = f(ti["chi"], 0)
    out = {"age": age, "ti": titanic, "days": {d[:3].lower(): str(o) for d, o in zip(DAYS, obs)}, "q": {"chi": f(q["chi"]), "p": pval(q["p"]), "e": f(q["exp"][0]), "e1": f(q["exp"][0], 1), "df": "6", "crit": f(chi_crit(.05, 6)), "ppct": pct(q["p"], 0), "partsum": f(sum(float(f(v)) for v in q["parts"]))},
           "part": {d[:3].lower(): f(v) for d, v in zip(DAYS, q["parts"])}, "dev": {d[:3].lower(): f(o - q["exp"][0]) for d, o in zip(DAYS, obs)}, "per": {d[:3].lower(): f"{v:,.0f}" for d, v in zip(DAYS, per)}, "allp": pval(chi_fit(allt)["p"])}
    for i, h in enumerate(("own", "rent")):
        out[h] = {"n": str(c["rt"][i])}
        for j, p in enumerate(order):
            q0 = p.lower()
            out[h].update({q0: str(C[i][j]), q0 + "p": pct(C[i][j] / c["rt"][i], 0), q0 + "e": f(c["exp"][i][j], 1), q0 + "x": f(c["parts"][i][j]), q0 + "d": ("+" if C[i][j] > c["exp"][i][j] else "") + f(C[i][j] - c["exp"][i][j], 1)})
    out["tot"] = {"n": f"{c['n']:,}", **{p.lower(): str(v) for p, v in zip(order, c["ct"])}, **{p.lower() + "p": pct(v / c["n"], 1) for p, v in zip(order, c["ct"])}}
    out["c"] = {"chi": f(c["chi"]), "df": "2", "p": pval(c["p"]), "excel": sci(c["p"], 3), "v": f(c["v"]), "crit": f(chi_crit(.05, 2)),
                "partsum": f(sum(float(f(v)) for row in c["parts"] for v in row))}
    assert 0.20 < C[0][0] / c["rt"][0] - C[1][0] / c["rt"][1] < 0.25  # "more than 20 percentage points"
    out["k"] = {"chi": f(k["chi"]), "p": pval(k["p"]), "df": "2", "n": f"{k['n']:,}", **{a: pct(r[0] / sum(r), 0) for a, r in zip(("cre", "ind", "ven"), R)}}
    out["col"] = {"h": H, "s": S, "w": W}
    out["x"] = {"stay": cell("Homeowner", "*Yes"), "unsure": cell("Homeowner", "Unsure"), "leave": cell("Homeowner", "*No"), "rstay": cell("Renter", "*Yes"), "day": f'=COUNTIF({rng(W, 501)},K2)'}
    # Section 5 uses the small file bike-trips-small.xlsx (150 trips) for the one-variable test. For the two-variable test the
    # reader types Section 4's six counts: music-census-18to24.xlsx has one homeowner, so its expected counts are far under 5.
    ts, ms = data["trips_s"], data["music_s"]
    assert len(ts) <= 150 and len(ms) <= 150 and letter(data["trips_s_columns"], "Weekday") == W
    assert [letter(data["music_s_columns"], x) for x in ("Housing", "StayInAustin")] == [H, S]
    sobs = [sum(r["Weekday"] == d for r in ts) for d in DAYS]
    sq = chi_fit(sobs)
    assert sq["p"] > 0.05 and sq["exp"][0] > 5                  # prose: the same decision as Section 4
    SC = [[sum(r["Housing"] == h and PLAN.get(r["StayInAustin"]) == p for r in ms) for p in order] for h in ("Homeowner", "Renter")]
    sc = chi_table(SC)
    assert min(map(min, sc["exp"])) < 5                         # prose: too few people for a chi-square test
    sn = len(ms) + 1
    scell = lambda h, w_: f'=COUNTIFS({rng(H, sn)},&quot;{h}&quot;,{rng(S, sn)},&quot;{w_}&quot;)'
    out["sm"] = {"daylist": ", ".join(str(o) for o in sobs[:-1]) + ", and " + str(sobs[-1]), "n": str(len(ts)), "music_n": str(len(ms)), "days": {d[:3].lower(): str(o) for d, o in zip(DAYS, sobs)},
                 "q": {"chi": f(sq["chi"]), "p": pval(sq["p"]), "e": f(sq["exp"][0])},
                 "rent_stay": str(SC[1][0]), "owners": str(sum(SC[0])), "min_exp": f(min(map(min, sc["exp"])), 1)}
    assert sum(SC[0]) == 1 and SC[1][0] > 20
    out["x"].update(sm_day=f'=COUNTIF({rng(W, len(ts) + 1)},K2)', sm_stay=scell("Renter", "*Yes"))
    # $ would start a formula and * would start italics when Quarto reads the value
    out["x"] = {k: v.replace("$", "&#36;").replace("*", "&#42;") for k, v in out["x"].items()}
    return out


def _check_practice():
    """Typed answers in exercises/19-*.qmd (hand-worked examples, not dataset numbers)."""
    r = round
    # Q1 to Q4: 120 calls to a hotline over four quarters of the day: 20, 24, 36, 40
    q = chi_fit([20, 24, 36, 40])
    assert q["exp"][0] == 30 and r(q["chi"], 2) == 9.07 and q["df"] == 3 and r(q["p"], 3) == 0.028 and r(100 / 30, 2) == 3.33
    # Q5 to Q9: 200 renters and 100 owners; heard of the program: 60 and 50
    t = chi_table([[60, 140], [50, 50]])
    assert r(t["exp"][0][0], 1) == 73.3 and r(t["chi"], 2) == 11.48 and r(100 * 60 / 110) == 55 and t["df"] == 1 and t["p"] < 0.001 and 60 / 200 == 0.3 and 50 / 100 == 0.5
    assert (4 - 1) * (3 - 1) == 6 and r(chi_right(10, 6), 3) == 0.125


_check_practice()
