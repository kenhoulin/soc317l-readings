"""Numbers for chapters/02-data-and-samples.qmd and its practice set (top-level key ch02).

variables(data) -> dict. Public data only (see load_external in ../compute.py), summaries only,
never a row. No class data.
  data["music"]  2022 Austin Music Census (volunteers): sample 1, Housing and RentStruggle.
  UT Healthyhorns Mental Health brief (n = src.healthyhorns.n): sample 2, published percentages only.
  data["trips"]  random sample of MetroBike trips: sample 3, DayType, Pass, and Minutes.
  data["trips_pop"] size of the population the trips were drawn from.
Real-world constants carry their source here and in data/sources-02-data-and-samples.md.
Made-up teaching scenarios are computed and asserted here so the prose cannot drift.
"""


def _prop(x, n):
    return {"x": str(x), "n": str(n), "phat": f"{x / n:.2f}", "pct": f"{100 * x / n:.0f}"}


def col_letter(i):
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# UT Healthyhorns Issues Brief: Mental Health, fall 2023 (ACHA-NCHA III; web survey Oct 8-Nov 12,
# 2023; 2,478 respondents; "graduate student" includes graduate and professional students).
# "Mental Health Service Utilization", received services in the last year.
HH_N = 2478
HH_SERV_UG, HH_SERV_GRAD = "29.7", "41.2"


# UT Austin, fall 2026: https://www.utexas.edu/about/facts-and-figures (accessed 2026-12-17).
# The survey was fall 2023, so the comparison of sizes below is a rough guide only.
UT_UNDERGRADS = 44556
UT_TOTAL = 55172


def variables(data):
    music, trips = data["music"], data["trips"]
    out = {}

    # Sample 1: the Music Census.
    n_all = len(music)
    last = n_all + 1  # header is row 1
    out["n"] = f"{n_all:,}"
    out["last_row"] = str(last)
    house_col = col_letter(data["music_columns"].index("Housing"))
    rent_col = col_letter(data["music_columns"].index("RentStruggle"))
    house = [r["Housing"] for r in music if r["Housing"] != ""]
    rent = [r["RentStruggle"] for r in music if r["RentStruggle"] != ""]
    n_rent = sum(1 for v in house if v == "Renter")
    n_yes = sum(1 for v in rent if v == "Yes")
    out["renter"] = _prop(n_rent, len(house))
    out["renter"]["n"] = f"{len(house):,}"
    out["struggle"] = _prop(n_yes, len(rent))
    out["struggle"]["n"] = f"{len(rent):,}"
    out["struggle"]["blank"] = f"{n_all - len(rent):,}"
    # Section 5: dividing by every row would count blanks as "no" and give a visibly lower share.
    out["struggle"]["wrong_phat"] = f"{n_yes / n_all:.2f}"
    assert n_yes / n_all < n_yes / len(rent) - 0.05
    out["house_col"], out["rent_col"] = house_col, rent_col

    # Sample 2: UT Healthyhorns. Compare its n with UT's enrollment (graduate and professional
    # students are in the survey, so the right total is all students, not undergraduates).
    out["ut"] = {
        "undergrads": f"{UT_UNDERGRADS:,}",
        "total": f"{UT_TOTAL:,}",
        "term": "fall 2026",
        "one_in": f"{round(UT_TOTAL / HH_N):,.0f}",
        "pct_of_total": f"{100 * HH_N / UT_TOTAL:.1f}",
    }
    out["hh"] = {"serv_ug": HH_SERV_UG, "serv_grad": HH_SERV_GRAD,
                 "gap": f"{float(HH_SERV_GRAD) - float(HH_SERV_UG):.1f}"}

    # Sample 3: the random sample of bike trips. A row is a trip, not a person.
    n_t = len(trips)
    pop_n = data["trips_pop"]["n"]
    weekend = sum(1 for r in trips if r["DayType"] == "Weekend")
    annual = sum(1 for r in trips if r["Pass"] == "Annual")
    long_ = sum(1 for r in trips if float(r["Minutes"]) > 30)
    assert n_t == 500 and pop_n > 100 * n_t
    assert all(r["DayType"] and r["Pass"] and r["Minutes"] for r in trips)
    assert annual > n_t / 2, "the prose says most sampled trips were on an annual pass"
    min_col = col_letter(data["trips_columns"].index("Minutes"))
    trips_last = n_t + 1
    out["trips"] = {
        "n": str(n_t),
        "pop_n": f"{pop_n:,}",
        "one_in": f"{round(pop_n / n_t):,}",
        "weekend": _prop(weekend, n_t),
        "annual": _prop(annual, n_t),
        "long": _prop(long_, n_t),
        "min_col": min_col,
        "last_row": str(trips_last),
    }

    # The "side by side" paragraph: the survey is the largest, the random sample the smallest.
    assert HH_N > n_all > n_t

    # Made-up tailgate poll in the story: 40 people asked, 34 say "a lot".
    tg = _prop(34, 40)
    assert tg["phat"] == "0.85" and tg["pct"] == "85"
    out["tailgate"] = tg

    # Excel formulas for section 5: Music Census (Housing, RentStruggle) and bike trips (Minutes).
    # Quotes and > are written as entities so the strings survive _variables.yml and sit inside
    # <code> in a table.
    b = f"{rent_col}2:{rent_col}{last}"
    h = f"{house_col}2:{house_col}{last}"
    c = f"{min_col}2:{min_col}{trips_last}"
    q = "&quot;"
    out["formula_html"] = {
        "count_yes": f"=COUNTIF({b},{q}Yes{q})",
        "count_all": f"=COUNTA({b})",
        "phat": f"=COUNTIF({b},{q}Yes{q})/COUNTA({b})",
        "renter": f"=COUNTIF({h},{q}Renter{q})/COUNTA({h})",
        "long": f"=COUNTIF({c},{q}&gt;30{q})/COUNTA({c})",
    }
    out["sm"] = small_files(data)
    return out


def small_files(data):
    """Section 5 (How to do it in Excel) uses music-census-18to24.xlsx (every respondent aged 18 to 24, a complete
    subset of the census) and bike-trips-small.xlsx (a random sample of the trips)."""
    music, trips = data["music_s"], data["trips_s"]
    n_all, n_t = len(music), len(trips)
    assert n_all <= 150 and n_t <= 150
    last, tlast = n_all + 1, n_t + 1
    hc = col_letter(data["music_s_columns"].index("Housing"))
    rc = col_letter(data["music_s_columns"].index("RentStruggle"))
    mc = col_letter(data["trips_s_columns"].index("Minutes"))
    house = [r["Housing"] for r in music if r["Housing"] != ""]
    rent = [r["RentStruggle"] for r in music if r["RentStruggle"] != ""]
    n_yes, n_rent = rent.count("Yes"), house.count("Renter")
    long_ = sum(1 for r in trips if float(r["Minutes"]) > 30)
    assert all(r["Minutes"] for r in trips) and long_ > 0
    assert 0 < sum(1 for r in music if r["HealthInsurance"] == "") < 10   # prose: a few people skipped the insurance question
    # prose: everyone in this age group answered both questions; most struggle with rent and most rent, unlike the whole census
    assert len(rent) == len(house) == n_all and all(r["AgeGroup"] == "18 to 24" for r in music)
    full_rent = [r["RentStruggle"] for r in data["music"] if r["RentStruggle"] != ""]
    assert n_yes / len(rent) > 0.5 > full_rent.count("Yes") / len(full_rent) and n_rent / len(house) > 0.5
    b, h, c, q = f"{rc}2:{rc}{last}", f"{hc}2:{hc}{last}", f"{mc}2:{mc}{tlast}", "&quot;"
    return {
        "n": str(n_all), "last_row": str(last), "rent_col": rc, "house_col": hc,
        "struggle": dict(_prop(n_yes, len(rent)), n=str(len(rent))),
        "renter": _prop(n_rent, len(house)),
        # a column of this file that does have blanks, to show ROWS against COUNTA
        "ins": (lambda ic, k: {"col": ic, "rows": str(n_all), "answered": str(k), "blank": str(n_all - k),
                               "f_rows": f"=ROWS({ic}2:{ic}{last})", "f_counta": f"=COUNTA({ic}2:{ic}{last})"})(
            col_letter(data["music_s_columns"].index("HealthInsurance")), sum(1 for r in music if r["HealthInsurance"] != "")),
        "trips": {"n": str(n_t), "min_col": mc, "last_row": str(tlast), "long": _prop(long_, n_t)},
        "formula_html": {
            "count_yes": f"=COUNTIF({b},{q}Yes{q})", "count_all": f"=COUNTA({b})",
            "phat": f"=COUNTIF({b},{q}Yes{q})/COUNTA({b})", "renter": f"=COUNTIF({h},{q}Renter{q})/COUNTA({h})",
            "long": f"=COUNTIF({c},{q}&gt;30{q})/COUNT({c})"},   # COUNT, because Minutes holds numbers
    }
