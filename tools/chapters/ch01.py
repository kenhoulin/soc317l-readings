"""Numbers for chapters/01-why-statistics.qmd and exercises/01-why-statistics.qmd (key ch01).

Two kinds of numbers:
  * A MADE-UP building of nine beds in West Campus (the chapter's running example and the
    widget widgets/01-claim-builder.js, which holds the same list). Nothing real.
  * Public data, SUMMARIES ONLY, from variables(data) (see load_external in ../compute.py): the
    City of Austin restaurant inspections (data["food"], Score). No class data. Never a row.
"""
import statistics as st

# Made-up monthly rents per bed. Keep in step with RENTS in widgets/01-claim-builder.js.
RENTS = [950, 1000, 1050, 1100, 1100, 1150, 1200, 1250, 3800]
YOURS = 1150
# The City's color bands (datasets/codebooks/restaurants.md): Red under 70, Yellow 70-89, Green 90+.
GREEN, YELLOW = 90, 70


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
        "list": ", ".join(money(r) for r in RENTS[:-1]) + ", and " + money(RENTS[-1]),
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
        # $ written as an entity so Pandoc does not read it as TeX math.
        "ad_list": ", ".join("&#36;" + money(r) for r in ad[:-1]) + ", and &#36;" + money(ad[-1]),
        "ad_mean": money(st.mean(ad)),
    }


def inspections(food, columns):
    vals = [float(r["Score"]) for r in food if r["Score"].strip() != ""]
    n = len(vals)
    assert n == len(food), "the prose says every place has a score"
    green = sum(1 for v in vals if v >= GREEN)
    yellow = sum(1 for v in vals if YELLOW <= v < GREEN)
    red = sum(1 for v in vals if v < YELLOW)
    assert green + yellow + red == n
    for r in food:  # the file's Color column agrees with the cutoffs
        v = float(r["Score"])
        assert r["Color"] == ("Green" if v >= GREEN else "Yellow" if v >= YELLOW else "Red")
    mean = st.mean(vals)
    # Claims in the prose: most places are Green, the mean is Green, about 1 in 3 is below 90,
    # hardly any are under 70.
    assert green > n / 2 and mean >= GREEN
    assert 0.30 < (n - green) / n < 0.37, "the prose says about one place in three is below 90"
    assert red / n < 0.01
    dates = sorted(r["InspectionDate"] for r in food)
    assert dates[0].startswith("2023-12") and dates[-1].startswith("2026-11")
    col = col_letter(columns.index("Score"))
    assert [columns.index(c) for c in ("Restaurant", "ZIP", "InspectionDate", "Score")] == [0, 1, 2, 3]
    last = len(food) + 1                       # header is row 1
    f_mean = f"=AVERAGE(Restaurants!${col}$2:${col}${last})"
    return {
        "n": f"{n:,}",
        "green_n": f"{green:,}", "green_pct": pct(green, n), "green_frac": f"{green / n:.3f}",
        "yellow_n": f"{yellow:,}", "yellow_pct": pct(yellow, n),
        "red_n": f"{red:,}", "red_pct": f"{100 * red / n:.1f}",
        "below_n": f"{n - green:,}", "below_pct": pct(n - green, n),
        "mean": f"{mean:.2f}",
        "sum": f"{sum(vals):,.0f}",
        "min": f"{min(vals):.0f}", "max": f"{max(vals):.0f}",
        "col": col,
        "n_cols": str(len(columns)),
        "last_row": str(last),
        # $ written as an entity so Pandoc does not read "$D$2:$D$" as TeX math (see compute.py).
        "formula_mean": f_mean.replace("$", "&#36;"),
        "short_range": f"{col}2:{col}{last}",
        "short_stop": str(last - 10),         # a range that stops ten rows early (section 5)
    }


def small_file(rows, columns, full, zip_n):
    """Section 5 (How to do it in Excel) uses datasets/restaurants-campus.xlsx: places in ZIP code 78705, near campus."""
    vals = [float(r["Score"]) for r in rows]
    n, mean = len(vals), st.mean(vals)
    assert n == len(rows) == zip_n and all(r["Score"].strip() for r in rows) and all(r["ZIP"] == "78705" for r in rows)   # every place in the ZIP code
    col = col_letter(columns.index("Score"))
    assert [columns.index(c) for c in ("Restaurant", "ZIP", "InspectionDate", "Score", "Color")] == [0, 1, 2, 3, 4]
    last = n + 1
    below = sum(1 for v in vals if v < GREEN)
    # prose: the campus mean is close to the mean of all Austin places but not equal to it; it is in the Green band; no score above 100
    assert mean >= GREEN
    assert f"{mean:.2f}" != full["mean"] and abs(mean - float(full["mean"])) < 2 and max(vals) <= 100
    short = st.mean(vals[:-10])              # the mean a range that stops ten rows early would give
    assert f"{short:.2f}" != f"{mean:.2f}" and abs(short - mean) < 1   # prose: wrong, and still believable
    return {"mean5": f"{mean:.5f}", "short_mean": f"{short:.2f}", "count_formula": f"=COUNT({col}2:{col}{last})",
            "zip_n": str(zip_n), "n": str(n), "mean": f"{mean:.2f}", "sum": f"{sum(vals):,.0f}", "min": f"{min(vals):.0f}", "max": f"{max(vals):.0f}",
            "below_n": str(below), "col": col, "n_cols": str(len(columns)), "last_row": str(last),
            "formula_mean": f"=AVERAGE(Restaurants!${col}$2:${col}${last})".replace("$", "&#36;"),
            "short_range": f"{col}2:{col}{last}", "short_stop": str(last - 10)}


def variables(data):
    food = inspections(data["food"], data["food_columns"])
    return {"bld": building(), "food": food,
            "sm": small_file(data["food_s"], data["food_s_columns"], food, sum(r["ZIP"] == "78705" for r in data["food"]))}
    # the campus file is the one small file allowed over 150 rows (194, the complete ZIP code)
