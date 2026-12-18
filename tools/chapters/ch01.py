"""Numbers for chapters/01-why-statistics.qmd and exercises/01-why-statistics.qmd (key ch01).

Two kinds of numbers:
  * A MADE-UP building of nine beds in West Campus (the chapter's running example and the
    widget widgets/01-claim-builder.js, which holds the same list). Nothing real.
  * Public data, SUMMARIES ONLY, from variables(data) (see load_external in ../compute.py): the
    Sleep Study (data["sleep"], AverageSleep) and a few published UT Healthyhorns percentages.
    No class data. Never a row.
"""
import statistics as st

# Made-up monthly rents per bed. Keep in step with RENTS in widgets/01-claim-builder.js.
RENTS = [950, 1000, 1050, 1100, 1100, 1150, 1200, 1250, 3800]
YOURS = 1150
# Published UT Healthyhorns figures, quoted with a citation only (src.healthyhorns.*).
# Source: Healthyhorns Issues Brief: Sleep, fall 2023 (ACHA-NCHA III, 2,478 UT students), the
# brief's only page (PDF page 1), "Sleep Duration, Weeknights" and "Met Sleep Recommendations".
HH_WEEKNIGHT_UNDER6 = "16.9"        # percent of respondents averaging under 6 hours on weeknights
HH_WEEKNIGHT_MET_UNDERGRAD = "52.6"  # percent of undergraduates meeting 7-9 hours on weeknights
HH_WEEKNIGHT_MET_GRAD = "57.8"       # same, graduate and professional students
SLEEP_LOW, SLEEP_HIGH = 7, 9         # National Sleep Foundation recommendation, hours per night


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def money(x):
    return f"{x:,.0f}"


def pct(k, n):
    return f"{100 * k / n:.0f}"


def building():
    n = len(RENTS)
    total = sum(RENTS)
    mean = total / n
    med = st.median(RENTS)
    below = sum(1 for r in RENTS if r < mean)
    ad = sorted(RENTS)[:3]
    rest = sorted(RENTS)[:-1]
    # The claims the prose makes, checked here so the page cannot drift from the arithmetic.
    assert total == 12600 and mean == 1400 and med == 1100 and below == 8 and n == 9
    assert st.mean(ad) == 1000 and st.median(ad) == 1000 and min(RENTS) == 950
    assert sum(1 for r in RENTS if r < YOURS) == 5 and YOURS in RENTS and YOURS > med
    assert st.mean(rest) == 1100 and max(rest) == 1250
    return {
        "n": str(n),
        "list": ", ".join(money(r) for r in RENTS[:-1]) + " and " + money(RENTS[-1]),
        "total": money(total),
        "mean": money(mean),
        "median": money(med),
        "lowest": money(min(RENTS)),
        "highest": money(max(RENTS)),
        "second_highest": money(max(rest)),
        "n_below_mean": str(below),
        "pct_below_mean": pct(below, n),
        "pct_below_mean_1dp": f"{100 * below / n:.1f}",
        "frac_below_mean": f"{below / n:.3f}",
        "yours": money(YOURS),
        "n_below_yours": str(sum(1 for r in RENTS if r < YOURS)),
        "yours_minus_median": money(YOURS - med),
        "mean_minus_yours": money(mean - YOURS),
        "ad_n": str(len(ad)),
        "ad_list": ", ".join(money(r) for r in ad[:-1]) + " and " + money(ad[-1]),
        "ad_mean": money(st.mean(ad)),
    }


def sleep_hours(sleep, columns):
    vals = [float(r["AverageSleep"]) for r in sleep if r["AverageSleep"].strip() != ""]
    n = len(vals)
    low = sum(1 for v in vals if v < SLEEP_LOW)
    mid = sum(1 for v in vals if SLEEP_LOW <= v <= SLEEP_HIGH)
    high = sum(1 for v in vals if v > SLEEP_HIGH)
    assert low + mid + high == n
    top = max((("under 7 hours", low), ("7 to 9 hours", mid), ("over 9 hours", high)), key=lambda x: x[1])
    # The prose says most students fall in the 7 to 9 group.
    assert top[0] == "7 to 9 hours", "AverageSleep: the prose says 7 to 9 hours is the biggest group"
    col = col_letter(columns.index("AverageSleep"))
    last = len(sleep) + 1                      # header is row 1
    rng = f"SleepStudy!${col}$2:${col}${last}"
    f_mean, f_count = f"=AVERAGE({rng})", f"=COUNT({rng})"
    return {
        "n": str(n),
        "n_rows": str(len(sleep)),
        "n_blank": str(len(sleep) - n),
        # Reads naturally for 0, 1 or many blanks.
        "blank_sentence": ("Nobody left it blank." if len(sleep) == n else
                           "One student left it blank, and that blank is left out of the counts."
                           if len(sleep) - n == 1 else
                           f"{len(sleep) - n} students left it blank, and blanks are left out of the counts."),
        "low_n": str(low), "low_pct": pct(low, n), "low_frac": f"{low / n:.3f}",
        "mid_n": str(mid), "mid_pct": pct(mid, n),
        "high_n": str(high), "high_pct": pct(high, n),
        "top": top[0], "top_n": str(top[1]), "top_pct": pct(top[1], n),
        "mean": f"{st.mean(vals):.2f}",
        "sum": f"{sum(vals):,.0f}",
        "min": f"{min(vals):.2f}", "max": f"{max(vals):.2f}",
        "col": col,
        "n_cols": str(len(columns)),
        "last_row": str(last),
        # $ written as an entity so Pandoc does not read "$B$2:$B$" as TeX math (see compute.py).
        "formula_mean": f_mean.replace("$", "&#36;"),
        "formula_count": f_count.replace("$", "&#36;"),
        "short_range": f"{col}2:{col}{last}",
        "short_stop": str(last - 10),         # a range that stops ten rows early (section 5)
    }


def variables(data):
    return {"bld": building(),
            "sl": sleep_hours(data["sleep"], data["sleep_columns"]),
            "hh": {"under6": HH_WEEKNIGHT_UNDER6, "met_ug": HH_WEEKNIGHT_MET_UNDERGRAD,
                   "met_grad": HH_WEEKNIGHT_MET_GRAD}}
