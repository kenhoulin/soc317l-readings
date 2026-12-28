"""Numbers and figures for chapters/16-correlation-inference.qmd and its practice set. Summaries only."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unit3_plot import *  # noqa: E402,F403

SEED, K = 316, 2000


def fig_luck():
    """2,000 random samples of 10, and of 225, from a world in which X and Y are unrelated."""
    W, H = 720, 320
    out, share = [], {}
    rng = random.Random(SEED)
    for k, n in enumerate((10, 225)):
        rs = []
        for _ in range(K):
            x, y = [rng.gauss(0, 1) for _ in range(n)], [rng.gauss(0, 1) for _ in range(n)]
            mx, my = mean(x), mean(y)
            rs.append(sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)))
        share[n] = sum(abs(r) >= 0.5 for r in rs) / K
        width = 0.1 if n == 10 else 0.05
        e, c = bins(rs, -1, width, round(2 / width))
        x0 = 30 + k * 350
        p = Panel(x0, x0 + 310, 50, 245, -1, 1, max(c) * 1.05)
        p.bars(e, c, hot=lambda a, b: a >= 0.5 - 1e-9 or b <= -0.5 + 1e-9)
        p.axis([-1, -0.5, 0, 0.5, 1], "Sample correlation, r", lambda t: f(t, 1))
        p.out.append(text(x0 + 155, 30, f"Samples of {n}", 16, "middle", 700))
        if n == 10:
            p.out += [text(p.sx(0.8), 138, "0.5 or", 14, "middle", 700, ORANGE), text(p.sx(0.8), 156, "more", 14, "middle", 700, ORANGE)]
        out += p.out
    out.append(text(360, 310, "Every sample comes from a population with a correlation of exactly 0.", 14, "middle", 400, MUTED))
    return doc(W, H, out, "Correlations in 2,000 random samples from a population with no correlation"), share


def fig_evict(rows, stu, fit, fit2):
    W, H = 720, 430
    p = Plot(72, 690, 24, 360, 0, 72, 0, 34)
    p.axes(range(0, 71, 10), range(0, 31, 10), "Residents below the poverty line (percent)", "Eviction cases per 100 rentals", size=14)
    far = 0
    for x, y in rows:
        if y > 34:
            far += 1
            continue
        p.dot(x, y, 4.5, BLUE, 0.55)
    for x, y in stu:
        p.dot(x, y, 8, ORANGE, 0.9, diamond)
    p.seg(0, fit[0], 72, fit[0] + fit[1] * 72, INK, 2.5, "7 5")
    p.seg(0, fit2[0], 46, fit2[0] + fit2[1] * 46, BLUE, 3)
    p.out += [halo(p.sx(60), p.sy(8.6), "all tracts", 14, "middle", 700), halo(p.sx(38), p.sy(13.2), "without student tracts", 14, "middle", 700, BLUE),
              halo(p.sx(60), p.sy(5.2), "5 student tracts", 14, "middle", 700, "#8a3d00"),
              text(690, 40, f"({far} tracts with rates above 34 are off the top)", 13, "end", 400, MUTED)]
    return doc(W, H, p.out, "Poverty and eviction filings in Austin census tracts"), far


def pack_r(r):
    return {"r": f(r["r"]), "absr": f(abs(r["r"])), "r3": f(r["r"], 3), "n": str(r["n"]), "df": str(r["df"]), "t": f(r["t"]), "abst": f(abs(r["t"])), "p": pval(r["p"]),
            "se": f(abs(r["r"] / r["t"]), 3), "r2": f(100 * r["r"] ** 2, 0), "rest": f(100 * (1 - r["r"] ** 2), 0), "r21": f(100 * r["r"] ** 2, 1), "one": f"{1 - r['r'] ** 2:.4f}",
            "tprinted": f(float(f"{r['r']:.3f}") / float(f"{abs(r['r'] / r['t']):.3f}"), 2), "frac": f"{(1 - r['r'] ** 2) / r['df']:.6f}"}


def variables(data):
    H = data["hoods"]
    assert all(r["Age18to24Pct"].strip() and r["PovertyPct"].strip() for r in H)

    def xy(a, b="EvictionRate", w=lambda r: True):
        q = [(float(r[a]), float(r[b])) for r in H if r[a].strip() and r[b].strip() and w(r)]
        return [i for i, _ in q], [j for _, j in q]
    student = lambda r: float(r["Age18to24Pct"]) > 50
    pov, inc, dip = (corr(*xy(v)) for v in ("PovertyPct", "MedianIncome", "NoDiplomaPct"))
    res = corr(*xy("PovertyPct", w=lambda r: not student(r)))
    sx, sy = xy("PovertyPct", w=student)
    assert len(sx) == 5 and sum(student(r) for r in H) == 5 and min(sx) > 50 and max(sy) < 4
    assert pov["p"] > 0.05 > res["p"] and res["p"] < 0.01 and inc["p"] < 0.001 and dip["p"] < 0.001 and inc["r"] < 0 < dip["r"]
    x, y = xy("PovertyPct")
    tops = sorted(y)[-2:]
    keep = [i for i, v in enumerate(y) if v < 50]
    noout = corr([x[i] for i in keep], [y[i] for i in keep])
    assert noout["p"] > 0.05 and len(keep) == len(y) - 2
    # "ordinary or low": four of the five student tracts are below the median, and all are below the third quartile
    assert sum(v < sorted(y)[len(y) // 2] for v in sy) == 4 and max(sy) < sorted(y)[3 * len(y) // 4]
    dx, dy = xy("NoDiplomaPct")
    dkeep = [i for i, v in enumerate(dy) if v < 50]
    dipno = corr([dx[i] for i in dkeep], [dy[i] for i in dkeep])
    assert len(dkeep) == len(dy) - 2 and dipno["r"] > dip["r"]
    friends = corr([0, 1, 2, 3, 4], [30, 40, 80, 60, 140])
    assert f(friends["r"]) == "0.87" and 0.05 < friends["p"] < 0.06
    svg, share = fig_luck()
    save("16-luck.svg", svg)
    assert share[225] == 0 and abs(share[10] - t2(0.5 * math.sqrt(8 / 0.75), 8)) < 0.02
    nx, ny = xy("PovertyPct", w=lambda r: not student(r))
    a, b = ols(y, x)["b"], ols(ny, nx)["b"]
    svg, far = fig_evict(list(zip(nx, ny)), list(zip(sx, sy)), a, b)
    assert far == 2
    save("16-evict.svg", svg)
    # typed: r = 0.6 with n = 18, then n = 6, and r = 0.3 with n = 18
    T = lambda r, n: r_test(r, n)
    assert abs(math.sqrt(0.64 / 16) - 0.2) < 1e-12 and abs(T(.6, 18)["t"] - 3) < 1e-9 and f"{T(.6, 18)['p']:.3f}" == "0.008" and f"{T(.6, 6)['t']:.2f}" == "1.50" and f"{T(.6, 6)['p']:.3f}" == "0.208"
    assert f"{math.sqrt(0.91 / 16):.3f}" == "0.238" and f"{T(.3, 18)['t']:.2f}" == "1.26" and f"{T(.3, 18)['p']:.3f}" == "0.226"
    rc = lambda n: t_crit(.05, n - 2) / math.sqrt(t_crit(.05, n - 2) ** 2 + n - 2)
    assert [f"{rc(n):.3f}" for n in (5, 10, 20, 30, 50, 100, 225, 1000)] == ["0.878", "0.632", "0.444", "0.361", "0.279", "0.197", "0.131", "0.062"]
    assert T(.07, 1000)["p"] < 0.05 and f"{rc(15):.2f}" == "0.51" and T(.07, 900)["p"] < 0.05 and f"{T(.07, 1000)['p']:.3f}" == "0.027" and f"{T(.08, 29)['p']:.3f}" == "0.680"
    # typed: widget prompts
    assert f"{T(.3, 20)['p']:.3f}" == "0.199" and f"{T(.3, 50)['p']:.3f}" == "0.034" and f"{T(.3, 20)['t']:.2f}" == "1.33" and f"{T(.09, 500)['p']:.3f}" == "0.044" and T(.09, 225)["p"] > 0.05
    assert f"{rc(20):.3f}" == "0.444" and T(.3, 30)["p"] > 0.05 and f"{100 * .09 ** 2:.1f}" == "0.8"
    # typed: spot the mistake
    assert f"{T(.12, 2000)['r'] ** 2:.3f}" == "0.014" and T(.12, 2000)["p"] < 0.001 and T(.55, 9)["p"] > 0.05 and f"{T(.55, 9)['p']:.3f}" == "0.125" and f"{rc(9):.2f}" == "0.67" and f"{T(.87, 10)['p']:.3f}" == "0.001"
    assert 0.05 * 20 == 1
    cols = data["hoods_columns"]
    L = {k: letter(cols, k) for k in ("PovertyPct", "EvictionRate", "MedianIncome", "NoDiplomaPct", "Age18to24Pct")}
    N = len(H) + 1
    R = lambda k: f"{L[k]}2:{L[k]}{N}"
    blank = sum(not r["EvictionRate"].strip() for r in H)
    n = len(H)
    # Section 5 uses the small file neighborhoods-small.xlsx (150 rows at most), a random sample of the tracts.
    HS = data["hoods_s"]
    assert len(HS) <= 150 and [letter(data["hoods_s_columns"], k) for k in L] == list(L.values())
    sq = lambda w: list(zip(*[(float(r["PovertyPct"]), float(r["EvictionRate"])) for r in HS if r["EvictionRate"].strip() and w(r)]))
    spov, sres = corr(*sq(lambda r: True)), corr(*sq(lambda r: not student(r)))
    k = sum(student(r) for r in HS)
    # prose: a few student tracts, all with an eviction rate; as in Section 4, r is not significant with them and is without them
    assert 2 <= k <= 5 and all(r["EvictionRate"].strip() for r in HS if student(r)) and sres["n"] == spov["n"] - k
    assert sres["r"] > spov["r"] > 0 and spov["p"] > 0.05 > sres["p"] and pov["p"] > 0.05 > res["p"] and spov["n"] < len(HS)
    SN, P, E = len(HS) + 1, L["PovertyPct"], L["EvictionRate"]
    order = sorted(HS, key=lambda r: -float(r["Age18to24Pct"]))        # Excel's sort, largest to smallest
    assert all(student(r) for r in order[:k]) and not student(order[k]) and float(order[k - 1]["Age18to24Pct"]) > float(order[k]["Age18to24Pct"])
    lastcol = letter(data["hoods_s_columns"], data["hoods_s_columns"][-1])
    A = L["Age18to24Pct"]
    small = {"rect": f"A1:{lastcol}{len(HS) + 1}", "tract1": order[0]["Tract"], "age1": order[0]["Age18to24Pct"], "agek": order[k - 1]["Age18to24Pct"], "agenext": order[k]["Age18to24Pct"],
             "agecol": A, "n2": f"=COUNTIFS({P}{k + 2}:{P}{SN},&quot;&lt;&gt;&quot;,{E}{k + 2}:{E}{SN},&quot;&lt;&gt;&quot;)",
             "pov": pack_r(spov), "res": pack_r(sres), "rows": str(len(HS)), "blank": str(len(HS) - spov["n"]),
             "k": ["two", "three", "four", "five"][k - 2], "klast": str(k + 1), "kstart": str(k + 2),
             "x": {"r": f"=CORREL({P}2:{P}{SN},{E}2:{E}{SN})", "n": f"=COUNTIFS({P}2:{P}{SN},&quot;&lt;&gt;&quot;,{E}2:{E}{SN},&quot;&lt;&gt;&quot;)",
                   "r2": f"=CORREL({P}{k + 2}:{P}{SN},{E}{k + 2}:{E}{SN})"}}
    assert n - blank == pov["n"] and 7 == 2 + 5
    return {"sm": small, "pov": pack_r(pov), "res": pack_r(res), "inc": pack_r(inc), "dip": pack_r(dip), "noout": pack_r(noout), "dipno": pack_r(dipno), "friends": pack_r(friends),
            "luck": {"p10": pct(share[10], 0), "k": f"{K:,}"}, "blank": str(blank), "rows": str(n), "ymean": f(mean(y), 1), "ymed": f(sorted(y)[len(y) // 2], 1),
            "top1": f(tops[1], 1), "top2": f(tops[0], 1), "stupov": f"{min(sx):.0f} to {max(sx):.0f}", "stuev": f"{min(sy):.1f} to {max(sy):.1f}",
            "col": {k.lower(): v for k, v in L.items()},
            "x": {"r": f"=CORREL({R('PovertyPct')},{R('EvictionRate')})", "n": f"=SUMPRODUCT(ISNUMBER({R('PovertyPct')})*ISNUMBER({R('EvictionRate')}))",
                  "r2": f"=CORREL({L['PovertyPct']}7:{L['PovertyPct']}{N},{L['EvictionRate']}7:{L['EvictionRate']}{N})",
                  "n2": f"=SUMPRODUCT(ISNUMBER({L['PovertyPct']}7:{L['PovertyPct']}{N})*ISNUMBER({L['EvictionRate']}7:{L['EvictionRate']}{N}))"}}


def _check_practice():
    """Typed answers in exercises/16-*.qmd (hand-worked examples, not dataset numbers)."""
    r = round
    # Q1 to Q6: r = 0.5, n = 14; then n = 77 (df 75)
    assert abs(math.sqrt(0.75 / 12) - 0.25) < 1e-12 and r_test(.5, 14)["t"] - 2 < 1e-9 and r(r_test(.5, 14)["p"], 3) == 0.069
    assert abs(math.sqrt(0.75 / 75) - 0.1) < 1e-12 and r(r_test(.5, 77)["t"], 6) == 5 and r_test(.5, 77)["p"] < 0.001
    # Q9: r = -0.28, n = 102; Q12: n = 52
    assert r(r_test(-.28, 102)["t"], 2) == -2.92 and r(r_test(-.28, 102)["p"], 3) == 0.004 and r(r_test(-.28, 52)["p"], 3) == 0.044
    assert 45 * .05 == 2.25 and 10 * 9 / 2 == 45


_check_practice()
