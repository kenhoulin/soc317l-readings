"""One-time step: turn the frozen City of Austin downloads into the small teaching files in datasets/.

Run by hand on the instructor's computer (needs pandas and openpyxl), never during the site build:
    python tools/prepare_austin.py
Raw downloads (not in this repository): ../external-data/austin/raw/, downloaded 2026-12-21.
Writes datasets/NAME.csv, datasets/NAME.xlsx (sheets: data + Codebook), datasets/codebooks/NAME.md,
datasets/README.md and datasets.qmd (the site page). Everything about a file is stated once, in FILES.
No file that a "How to do it in Excel" section asks students to open may have more than SMALL_N (150) rows, except the
complete campus ZIP code (restaurants-campus, 194 rows): a longer file
gets a small file beside it (the _small entries): a complete subset where a meaningful one exists, a subset and then a
random sample where the subset is still too long, and a plain random sample otherwise. Section 5 uses the small file while
Section 4 keeps the full file.
"""
import importlib.util
import json
from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT.parent / "external-data" / "austin" / "raw"
OUT = ROOT / "datasets"
SEED, FROZEN = 317, "2026-12-21"
PORTAL = "https://data.austintexas.gov/d/"
TERMS = "https://data.austintexas.gov/stories/s/ranj-cccq"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def read(name):
    # "None" is a real answer in the Music Census, so only empty cells count as missing.
    return pd.read_csv(RAW / name, keep_default_na=False, na_values=[""], low_memory=False)


def pets():
    s = read("shelter_outcomes.csv")
    s = s[s.outcome_status.str.startswith("Adopted", na=False) & s.type.isin(["Dog", "Puppy", "Cat", "Kitten"])]
    s = s.sort_values(["outcome_date", "id"])
    age = (pd.to_datetime(s.intake_date) - pd.to_datetime(s.date_of_birth, errors="coerce")).dt.days / 365.25
    return pd.DataFrame({
        "Species": s.type.replace({"Puppy": "Dog", "Kitten": "Cat"}), "Name": s["name"].str.strip("* ").str.title().where(lambda x: ~x.isin(["Unknown", "N/A", "Na"])), "Sex": s.sex.where(s.sex != "Unknown"),
        "Breed": s.primary_breed, "Color": s.primary_color, "BlackCoat": (s.primary_color == "Black").map({True: "Yes", False: "No"}),
        "AgeYears": age.where(age >= 0).round(1), "AdoptedMonth": s.outcome_date.str[:7], "DaysInShelter": s.days_in_shelter.astype(int)})


def dogs():
    p = pets()
    return p[p.Species == "Dog"].drop(columns="Species")


def pets_sample():
    p = pets()
    return p.groupby("Species").sample(500, random_state=SEED).sort_values(["Species", "AdoptedMonth"])


def restaurants():
    f = read("food_inspections.csv")
    f = f[(f.process_description == "Routine Inspection") & (f.score > 0)]
    f = f.sort_values(["inspection_date", "inspectionid"]).drop_duplicates("facility_id", keep="last")
    f = f.assign(ZIP=pd.to_numeric(f.zip_code.astype(str).str[:5], errors="coerce").astype("Int64")).sort_values(["ZIP", "restaurant_name", "facility_id"])
    return pd.DataFrame({"Restaurant": f.restaurant_name.str.strip(), "ZIP": f.ZIP, "InspectionDate": f.inspection_date.str[:10],
                         "Score": f.score.astype(int),
                         "Color": pd.cut(f.score, [0, 69.5, 89.5, 100], labels=["Red", "Yellow", "Green"]).astype(str)})


def neighborhoods():
    d = read("lemi_2026.csv")
    place = d.name.str.extract(r"Census Tract ([\d.]+); (\w+) County")
    cols = {"Population": "total_population", "MedianIncome": "med_hh_income", "PovertyPct": "poverty_pct", "UninsuredPct": "uninsured_pct",
            "NoDiplomaPct": "lths_pct", "Age18to24Pct": "age_18_24_pct", "FemalePct": "female_pct", "SurfaceTempF": "max_lst_f",
            "EvictionRate": "evict_fil_rate", "LifeExpectancy": "le_2020_normalized"}
    out = pd.DataFrame({"Tract": place[0], "County": place[1]})
    for k, v in cols.items():
        out[k] = pd.to_numeric(d[v]).round(0 if k in ("Population", "MedianIncome") else 1)
    return out.astype({"Population": "Int64", "MedianIncome": "Int64"})


def music():
    m = read("music_census_2022.csv")
    m = m[m.primary_music_ecosystem_sector.isin(["Music Creative", "Music Industry", "Music Venue or Presenter"])]
    h = m.current_housing
    housing = pd.Series(pd.NA, index=m.index, dtype="object")
    housing[h.notna()] = "Other"
    housing[h.str.contains("Renter", na=False)] = "Renter"
    housing[h.str.contains("Homeowner", na=False)] = "Homeowner"
    a = m.affordability_struggles
    return pd.DataFrame({
        "Role": m.primary_music_ecosystem_sector.replace({"Music Creative": "Creative", "Music Industry": "Industry", "Music Venue or Presenter": "Venue"}),
        "YearsExperience": m.years_experience, "Housing": housing,
        "RentStruggle": a.str.contains("Rent or Mortgage", na=False).map({True: "Yes", False: "No"}).where(a.notna()),
        "HealthInsurance": m.health_insurance_currently.map({"Yes": "Yes", "Lack Recently Lost": "No", "Lack for Past 2 or More Years": "No"}),
        "StayInAustin": m.intent_to_stay_in_austin,
        "LivesInAustin": m.city_of_austin_resident.astype("string").str.lower().map({"true": "Yes", "false": "No"}),
        "DistanceMiles": pd.to_numeric(m.residence_distance_from), "AgeGroup": m.age.where(~m.age.str.startswith("Prefer", na=False))})


def trips():
    b = read("bike_trips_2025_26.csv")
    b = b[b.trip_duration_minutes <= 120]
    t = pd.to_datetime(b.checkout_datetime)
    day = t.dt.day_name()
    return pd.DataFrame({"Date": t.dt.strftime("%Y-%m-%d"), "Weekday": day, "DayType": day.isin(DAYS[5:]).map({True: "Weekend", False: "Weekday"}),
                         "Hour": t.dt.hour, "Pass": b.membership_type.replace({"Pay-as-you-ride": "Pay as you ride"}),
                         "StartStation": b.checkout_kiosk.str.strip(), "Minutes": b.trip_duration_minutes.round(1)})


def bike_sample():
    return trips().sample(500, random_state=SEED).sort_values(["Date", "Hour"])


def bike_days():
    g = trips().groupby(["Date", "Weekday", "DayType"], as_index=False)
    return g.agg(Trips=("Minutes", "size"), MeanMinutes=("Minutes", "mean")).round({"MeanMinutes": 1})


def bike_day_sample():
    s = bike_days().groupby("DayType").sample(20, random_state=SEED).sort_values(["DayType", "Date"])
    return pd.DataFrame({"Date": s.Date, "Weekday": s.Weekday, "DayType": s.DayType, "Weekend": (s.DayType == "Weekend").astype(int),
                         "Trips": s.Trips, "MeanMinutes": s.MeanMinutes})


def inspection_pairs():
    f = read("food_inspections.csv")
    f = f[(f.process_description == "Routine Inspection") & (f.score > 0)].sort_values(["inspection_date", "inspectionid"])
    f = f.assign(ZIP=pd.to_numeric(f.zip_code.astype(str).str[:5], errors="coerce").astype("Int64"))
    g = f.groupby("facility_id").tail(2).groupby("facility_id").agg(
        name=("restaurant_name", "last"), ZIP=("ZIP", "last"), d1=("inspection_date", "first"), s1=("score", "first"),
        d2=("inspection_date", "last"), s2=("score", "last"), k=("score", "size"))
    g = g[g.k == 2].reset_index().sort_values(["ZIP", "name", "facility_id"])
    return pd.DataFrame({"Restaurant": g.name.str.strip(), "ZIP": g.ZIP, "PreviousDate": g.d1.str[:10], "PreviousScore": g.s1.astype(int),
                         "LatestDate": g.d2.str[:10], "LatestScore": g.s2.astype(int)})


BREEDS = {"American Pit Bull Terrier": "PitBull", "Chihuahua - Smooth": "Chihuahua", "German Shepherd": "GermanShepherd", "Labrador Retriever": "Labrador"}


def dog_breeds():
    d = dogs()
    s = d[d.Breed.isin(list(BREEDS))].groupby("Breed").sample(50, random_state=SEED)
    return pd.DataFrame({new: s[s.Breed == old].DaysInShelter.to_numpy() for old, new in BREEDS.items()})


def neighborhood_health():
    n = neighborhoods().dropna(subset=["LifeExpectancy", "SurfaceTempF", "MedianIncome", "NoDiplomaPct"])
    return pd.DataFrame({"Tract": n.Tract, "LifeExpectancy": n.LifeExpectancy, "SurfaceTempF": n.SurfaceTempF,
                         "Income10K": (n.MedianIncome.astype(float) / 10000).round(2), "NoDiplomaPct": n.NoDiplomaPct})


def crash_victims():
    c = read("crash_victims.csv")
    c = c.assign(Year=c.crash_timestamp_ct.str[:4].astype(int))
    c = c[c.Year.between(2016, 2025) & (c.is_temp_record.astype(str).str.lower() != "true")].sort_values(["Year", "id"])
    mode = c.mode_desc.where(c.mode_desc.isin(["Passenger car", "Pedestrian", "Motorcycle", "Bicycle", "E-scooter", "Large passenger vehicle"]), "Other")
    return pd.DataFrame({"Year": c.Year, "Mode": mode.replace({"Passenger car": "Car", "Large passenger vehicle": "SUV or truck"}),
                         "Outcome": c.prsn_injry_sev_id.astype(int).map({1: "Seriously injured", 4: "Killed"}),
                         "Age": c.prsn_age.where(c.prsn_age <= 105).astype("Int64"),
                         "Sex": c.prsn_sex_label.map({"MALE": "Male", "FEMALE": "Female"})})


def crash_years():
    y = read("crashes_by_year.csv")
    y = y[y.year.between(2010, 2025)]
    return pd.DataFrame({"Year": y.year, "Crashes": y.crashes, "Deaths": y.deaths, "SeriousInjuries": y.serious})


SMALL_N = 150  # the most rows a student file used in a "How to do it in Excel" section may have


def small(df, n=SMALL_N):
    """A simple random sample of n rows, kept in the parent file's row order."""
    return df.sample(n, random_state=SEED).sort_index()


def restaurants_campus():
    """A complete subset, not a sample: every place in the ZIP code west and north of campus. At 194 rows it is the one
    file allowed over SMALL_N (the instructor's decision, 2026-12-28), so that there is no sampling to explain."""
    r = restaurants()
    return r[r.ZIP == 78705]


def restaurants_two_zips():
    r = restaurants()
    return pd.concat([small(r[r.ZIP == z], SMALL_N // 2) for z in (78702, 78704)])


def dogs_small():
    return small(dogs())


def pets_small():
    p = pets_sample()
    return pd.concat([small(p[p.Species == k], SMALL_N // 2) for k in ("Cat", "Dog")])


def neighborhoods_small():
    return small(neighborhoods())


def music_young():
    """A complete subset, not a sample: every respondent who gave an age of 18 to 24."""
    m = music()
    m = m[m.AgeGroup == "18 to 24"]
    assert len(m) <= SMALL_N
    return m


def bike_small():
    return small(bike_sample().reset_index(drop=True))


def pairs_small():
    p = inspection_pairs()
    return small(p[p.ZIP == 78745])


def health_small():
    return small(neighborhood_health())


PET_COLS = {
    "Name": ("Nominal", "The animal's name in the shelter's records. Blank if none or unknown."), "Sex": ("Nominal", "Male or Female. Blank if unknown."),
    "Breed": ("Nominal", "Primary breed, as judged by shelter staff."), "Color": ("Nominal", "Primary coat color."),
    "BlackCoat": ("Nominal (yes/no)", "Yes if Color is exactly Black. Mixed names such as Black Brindle count as No."),
    "AgeYears": ("Ratio", "Age in years on arrival, from the recorded birth date, which is often an estimate. Blank if no usable birth date."),
    "AdoptedMonth": ("Interval (date)", "Year and month of the adoption."), "DaysInShelter": ("Ratio", "Days from arrival to adoption, including time in foster care if the shelter counts it.")}
PET_NOTE = ["Kept adoptions only (any outcome whose name starts with Adopted). Transfers, returns to owners, and deaths are not in the file.",
            "Puppies count as dogs and kittens as cats.", "One row is one adoption. An animal that was returned and adopted again appears more than once."]
PET_WHO = "{n} adopted from the Austin Animal Center, May 2025 to December 21, 2026: every recorded adoption since the shelter changed computer systems."
BIKE_NOTE = ["The City's file already leaves out trips under 2 minutes and trips by staff.", "Left out {long} trips longer than 120 minutes (0.2 percent), many of which look like bikes that were not docked properly.",
             "September 1, 2025 to the morning of May 24, 2026, when the service paused for the summer."]
FILES = {
    "restaurants": dict(fn=restaurants, title="Restaurant inspections", sheet="Restaurants", ids=["ecmv-9xxi"], city="Food Establishment Inspection Scores", dept="Austin Public Health",
        unit="One place that serves food, at its most recent routine inspection", who="{n} places that serve food in the Austin area, mostly restaurants, but also school kitchens, clubs, and stores.",
        cols={"Restaurant": ("Nominal", "Name of the place. Chains appear once per location."), "ZIP": ("Nominal", "Five-digit ZIP code. Digits, but only a label. Blank if missing."),
              "InspectionDate": ("Interval (date)", "Date of the inspection, December 2023 to November 2026."), "Score": ("Ratio", "Inspection score out of 100. Higher is better."),
              "Color": ("Ordinal", "The City's color band: Red (under 70), Yellow (70 to 89), Green (90 or more).")},
        notes=["Kept each place's latest routine inspection. Follow-up inspections are left out.", "Left out blank scores and a few scores of 0, which look like missing entries.", "Sorted by ZIP code, so each ZIP code sits in one block of rows."]),
    "adopted-dogs": dict(fn=dogs, title="Adopted dogs", sheet="Dogs", ids=["gsvs-ypi7"], city="Austin Animal Center Outcomes", dept="Austin Animal Services", unit="One dog adoption",
        who=PET_WHO.replace("{n}", "{n} dogs"), cols=PET_COLS, notes=PET_NOTE),
    "pets-sample": dict(fn=pets_sample, title="Adopted dogs and cats (random sample)", sheet="Pets", ids=["gsvs-ypi7"], city="Austin Animal Center Outcomes", dept="Austin Animal Services", unit="One adoption",
        who="A random sample of 500 dog adoptions and 500 cat adoptions from the Austin Animal Center, May 2025 to December 21, 2026.",
        cols={"Species": ("Nominal", "Dog or Cat."), **PET_COLS}, notes=PET_NOTE + [f"Drawn at random once with a fixed seed ({SEED})."]),
    "neighborhoods": dict(fn=neighborhoods, title="Austin neighborhoods", sheet="Neighborhoods", ids=["q7j6-qjnj"], city="Levers of Economic Mobility Index (LEMI), 2026 release", dept="Austin Equity and Inclusion",
        unit="One census tract, a neighborhood of roughly 4,000 people", who="{n} census tracts that lie wholly or partly in Austin.",
        cols={"Tract": ("Nominal", "Census tract number. A label, not a quantity."), "County": ("Nominal", "Travis, Williamson, or Hays."), "Population": ("Ratio", "Number of residents."),
              "MedianIncome": ("Ratio", "Median household income in dollars. 250001 means more than $250,000. Blank if not available."), "PovertyPct": ("Ratio", "Percent of residents below the poverty line. Students living off campus are counted."),
              "UninsuredPct": ("Ratio", "Percent of residents without health insurance."), "NoDiplomaPct": ("Ratio", "Percent of adults 25 and older without a high school diploma."),
              "Age18to24Pct": ("Ratio", "Percent of residents aged 18 to 24."), "FemalePct": ("Ratio", "Percent of residents who are female."),
              "SurfaceTempF": ("Interval", "Highest land surface temperature in summer 2024, in degrees Fahrenheit, from satellite images. The ground gets hotter than the air."),
              "EvictionRate": ("Ratio", "Eviction cases filed in 2024 per 100 renter-occupied homes. Blank where the City has no value, mostly outside Travis County."),
              "LifeExpectancy": ("Ratio", "Life expectancy at birth, in years. Blank if not available.")},
        notes=["Kept 12 of the 195 columns and shortened their names.", "Percentages, temperature, eviction rate, and life expectancy are rounded to one decimal.",
               "Income, poverty, insurance, education, age, and sex are Census Bureau survey estimates (2024 American Community Survey, 5-year), so each has a margin of error."]),
    "music-census": dict(fn=music, title="Austin Music Census", sheet="MusicCensus", ids=["an3p-3yqx"], city="2022 Music Census Details", dept="Austin Arts, Culture, Music, and Entertainment",
        unit="One person who works in Austin music", who="{n} people who work in Austin music and chose to answer an online survey in 2022. It is called a census, but people volunteered, so it is not a count of everyone and not a random sample.",
        cols={"Role": ("Nominal", "Creative (such as musicians), Industry, or Venue."), "YearsExperience": ("Ordinal", "Years in music: Less than 3, 3 to 5, 6 to 10, More than 10."),
              "Housing": ("Nominal", "Homeowner, Renter, or Other (such as sharing without a lease, or no stable housing)."), "RentStruggle": ("Nominal (yes/no)", "Yes if the person listed rent or mortgage among the things they struggle to afford."),
              "HealthInsurance": ("Nominal (yes/no)", "Has health insurance now. Don't know is blank."), "StayInAustin": ("Ordinal", "Plans to stay in Austin: Definitely No, Maybe No, Unsure, Maybe Yes, Definitely Yes."),
              "LivesInAustin": ("Nominal (yes/no)", "Lives in the City of Austin."), "DistanceMiles": ("Ratio", "Distance of the person's home from downtown Austin, in miles."),
              "AgeGroup": ("Ordinal", "18 to 24, 25 to 39, 40 to 54, 55 to 64, 65 or more.")},
        notes=["Kept 9 of the 107 columns, and only people who said which part of the music world they work in.", "Race, gender, and sexual orientation are left out to protect privacy.",
               "Housing answers with several choices were grouped: any answer with Homeowner is Homeowner, otherwise any with Renter is Renter.", "Many people skipped questions. A skipped question is a blank cell."]),
    "bike-trips": dict(fn=bike_sample, title="MetroBike trips (random sample)", sheet="Trips", ids=["tyfh-5r8s"], city="Austin MetroBike Trips", dept="Austin Transportation and Public Works", unit="One bike-share trip",
        who="A random sample of 500 trips from the {pop} MetroBike trips taken between September 1, 2025 and May 24, 2026.",
        cols={"Date": ("Interval (date)", "Day the trip began."), "Weekday": ("Nominal", "Day of the week."), "DayType": ("Nominal", "Weekday (Monday to Friday) or Weekend."), "Hour": ("Interval", "Hour the trip began, 0 to 23."),
              "Pass": ("Nominal", "Annual, 31 Day Pass, 1 Day Pass, or Pay as you ride."), "StartStation": ("Nominal", "Station where the bike was checked out."), "Minutes": ("Ratio", "Length of the trip in minutes, rounded to one decimal.")},
        notes=BIKE_NOTE + [f"Drawn at random once with a fixed seed ({SEED})."]),
    "bike-days": dict(fn=bike_days, title="MetroBike trips by day", sheet="Days", ids=["tyfh-5r8s"], city="Austin MetroBike Trips", dept="Austin Transportation and Public Works", unit="One day",
        who="{n} days, September 1, 2025 to May 24, 2026, built by adding up {pop} trips.",
        cols={"Date": ("Interval (date)", "The day."), "Weekday": ("Nominal", "Day of the week."), "DayType": ("Nominal", "Weekday (Monday to Friday) or Weekend."), "Trips": ("Ratio", "Number of trips that began that day."), "MeanMinutes": ("Ratio", "Mean length of that day's trips, in minutes.")},
        notes=BIKE_NOTE),
    "bike-day-sample": dict(fn=bike_day_sample, title="MetroBike days (random sample)", sheet="DaySample", ids=["tyfh-5r8s"], city="Austin MetroBike Trips", dept="Austin Transportation and Public Works", unit="One day",
        who="A random sample of 20 weekdays and 20 weekend days from the 264 days with trips between September 1, 2025 and May 24, 2026.",
        cols={"Date": ("Interval (date)", "The day."), "Weekday": ("Nominal", "Day of the week."), "DayType": ("Nominal", "Weekday (Monday to Friday) or Weekend."), "Weekend": ("Nominal (0/1)", "DayType as a number: 1 for a weekend day, 0 for a weekday."),
              "Trips": ("Ratio", "Number of trips that began that day."), "MeanMinutes": ("Ratio", "Mean length of that day's trips, in minutes.")},
        notes=BIKE_NOTE[:2] + ["September 1, 2025 to the morning of May 24, 2026, when the service paused for the summer.", f"Drawn at random once with a fixed seed ({SEED}).", "Sorted by DayType: the 20 weekdays come first, then the 20 weekend days."]),
    "inspection-pairs": dict(fn=inspection_pairs, title="Restaurant inspections in pairs", sheet="Pairs", ids=["ecmv-9xxi"], city="Food Establishment Inspection Scores", dept="Austin Public Health",
        unit="One place that serves food, with its two most recent routine inspections", who="{n} places that serve food in the Austin area and have at least two routine inspections on record.",
        cols={"Restaurant": ("Nominal", "Name of the place. Chains appear once per location."), "ZIP": ("Nominal", "Five-digit ZIP code. Digits, but only a label. Blank if missing."),
              "PreviousDate": ("Interval (date)", "Date of the inspection before the latest one."), "PreviousScore": ("Ratio", "Score at that inspection, out of 100."),
              "LatestDate": ("Interval (date)", "Date of the latest inspection."), "LatestScore": ("Ratio", "Score at the latest inspection, out of 100.")},
        notes=["Kept each place's two latest routine inspections. Follow-up inspections are left out, and so are places with only one routine inspection.",
               "Left out blank scores and a few scores of 0, which look like missing entries.", "Sorted by ZIP code, so each ZIP code sits in one block of rows."]),
    "dog-breeds": dict(fn=dog_breeds, title="Days in the shelter, four breeds (random samples)", sheet="Breeds", ids=["gsvs-ypi7"], city="Austin Animal Center Outcomes", dept="Austin Animal Services",
        unit="Four separate dogs, one per column. Dogs in the same row have nothing to do with each other", who="Random samples of 50 adoptions each from the four most common breed labels, Austin Animal Center, May 2025 to December 21, 2026.",
        cols={"PitBull": ("Ratio", "Days from arrival to adoption, dogs labeled American Pit Bull Terrier."), "Chihuahua": ("Ratio", "The same, dogs labeled Chihuahua - Smooth."),
              "GermanShepherd": ("Ratio", "The same, dogs labeled German Shepherd."), "Labrador": ("Ratio", "The same, dogs labeled Labrador Retriever.")},
        notes=["Drawn from the file Adopted dogs, where each dog is one row. Here each breed is one column, the layout that Excel's Anova tool needs.",
               "Breeds are the shelter staff's best guess, usually by eye.", f"Drawn at random once with a fixed seed ({SEED})."]),
    "neighborhood-health": dict(fn=neighborhood_health, title="Austin neighborhoods: heat, income, and life expectancy", sheet="Health", ids=["q7j6-qjnj"], city="Levers of Economic Mobility Index (LEMI), 2026 release", dept="Austin Equity and Inclusion",
        unit="One census tract, a neighborhood of roughly 4,000 people", who="{n} census tracts in Austin with no missing values in these columns.",
        cols={"Tract": ("Nominal", "Census tract number. A label, not a quantity."), "LifeExpectancy": ("Ratio", "Life expectancy at birth, in years."),
              "SurfaceTempF": ("Interval", "Highest land surface temperature in summer 2024, in degrees Fahrenheit, from satellite images. The ground gets hotter than the air."),
              "Income10K": ("Ratio", "Median household income in units of $10,000, so 7.5 means $75,000. 25 means more than $250,000."), "NoDiplomaPct": ("Ratio", "Percent of adults 25 and older without a high school diploma.")},
        notes=["Taken from the file Austin neighborhoods. Tracts with a blank in any of these columns are left out, because Excel's Regression tool does not accept blanks.",
               "Income is divided by 10,000 so that one unit is a meaningful step.", "Income and education are Census Bureau survey estimates (2024 American Community Survey, 5-year), so each has a margin of error."]),
    "crash-victims": dict(fn=crash_victims, title="Serious crash victims", sheet="Victims", ids=["xecs-rpy9"], city="Austin Crash Report Data: Crash Victim Demographic Records", dept="Austin Transportation and Public Works, Vision Zero",
        unit="One person killed or seriously injured in a traffic crash", who="{n} people killed or seriously injured in crashes in Austin, 2016 to 2025. People with minor injuries or none are not in the file.",
        cols={"Year": ("Interval", "Year of the crash."), "Mode": ("Nominal", "How the person was traveling: Car, SUV or truck, Motorcycle, Pedestrian, Bicycle, E-scooter, or Other."), "Outcome": ("Ordinal", "Seriously injured or Killed."),
              "Age": ("Ratio", "Age in years. Blank if missing or over 105."), "Sex": ("Nominal", "As recorded by police. Blank if unknown.")},
        notes=["Exact dates, places, and ethnicity are left out to protect privacy.", "SUV or truck is the City's category Large passenger vehicle.", "The City may still revise recent years."]),
    "crashes-by-year": dict(fn=crash_years, title="Crashes by year", sheet="Years", ids=["y2wy-tgr5"], city="Austin Crash Report Data: Crash Level Records", dept="Austin Transportation and Public Works, Vision Zero",
        unit="One year", who="{n} years, 2010 to 2025, built by adding up every crash record.",
        cols={"Year": ("Interval", "Calendar year."), "Crashes": ("Ratio", "Number of crashes on record."), "Deaths": ("Ratio", "People killed."), "SeriousInjuries": ("Ratio", "People with a suspected serious injury.")},
        notes=["2026 is left out because the year is not complete.", "The City may still revise recent years."]),
}


def _small(parent, key, fn, title, who, extra=(), sampled=True):
    """A file of SMALL_N rows or fewer for the Excel sections. Prefer a complete, meaningful subset of the full file
    (sampled=False). Where the natural subset is still too long, subset first and then sample. Draw a plain random
    sample only where no such group exists or where the chapter is about random samples (the bike trips)."""
    m = dict(FILES[parent])
    if not sampled:
        m.update(fn=fn, title=title, who=who, parent=parent,
                 notes=list(extra) + [f"Taken from the file {FILES[parent]['title']}, and kept in that file's row order. That file's codebook says how the data were cleaned.",
                                      "Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers describe a larger group than this file does."])
        return key, m
    m.update(fn=fn, title=title, who=who, parent=parent,
             notes=list(extra) + [f"Drawn at random once with a fixed seed ({SEED}) from the file {FILES[parent]['title']}, and kept in that file's row order. That file's codebook says how the data were cleaned.",
                                  "Made small so that you can see the whole sheet. Section 4 of each chapter uses the full file, so its numbers are close to the ones you get from this file, but not the same."])
    return key, m


_SMALL = dict([
    _small("restaurants", "restaurants-campus", restaurants_campus, "Restaurant inspections near campus",
           "All {n} places that serve food in ZIP code 78705, which covers West Campus and the blocks north of campus: restaurants, coffee shops, and the kitchens of dorms and co-ops. This is every such place in the file, not a sample of them.",
           ["Kept only ZIP code 78705."], sampled=False),
    _small("restaurants", "restaurants-two-zips", restaurants_two_zips, "Restaurant inspections, two ZIP codes (small sample)",
           "A random sample of 75 of the {z1} places in ZIP code 78702 (East Austin) and 75 of the {z2} places in ZIP code 78704 (South Austin).",
           ["Sorted by ZIP code: the 75 places in 78702 come first, then the 75 places in 78704."]),
    _small("adopted-dogs", "adopted-dogs-small", dogs_small, "Adopted dogs (small sample)",
           "A random sample of {n} of the {parent_n} dog adoptions at the Austin Animal Center, May 2025 to December 21, 2026."),
    _small("pets-sample", "pets-small", pets_small, "Adopted dogs and cats (small sample)",
           "A random sample of 75 cat adoptions and 75 dog adoptions from the Austin Animal Center, May 2025 to December 21, 2026.",
           ["Sorted by species: the 75 cats come first, then the 75 dogs."]),
    _small("neighborhoods", "neighborhoods-small", neighborhoods_small, "Austin neighborhoods (small sample)",
           "A random sample of {n} of the {parent_n} census tracts that lie wholly or partly in Austin."),
    _small("music-census", "music-census-18to24", music_young, "Austin Music Census, ages 18 to 24",
           "All {n} people in the Austin Music Census who gave their age as 18 to 24. This is every such person in the file, not a sample of them. Like everyone in the census, they volunteered, so they are not a random sample of young music workers.",
           ["Kept only the rows where AgeGroup is 18 to 24."], sampled=False),
    _small("bike-trips", "bike-trips-small", bike_small, "MetroBike trips (small sample)",
           "A random sample of {n} trips from the {pop} MetroBike trips taken between September 1, 2025 and May 24, 2026."),
    _small("inspection-pairs", "inspection-pairs-small", pairs_small, "Restaurant inspections in pairs, ZIP code 78745 (small sample)",
           "A random sample of {n} of the {z3} places in ZIP code 78745 (South Austin) that have at least two routine inspections on record."),
    _small("neighborhood-health", "neighborhood-health-small", health_small, "Austin neighborhoods: heat, income, and life expectancy (small sample)",
           "A random sample of {n} of the {parent_n} census tracts in Austin with no missing values in these columns."),
])
# Each small file is listed right after the full file it was drawn from.
FILES = {k2: m2 for k, m in FILES.items() for k2, m2 in [(k, m)] + [(a, b) for a, b in _SMALL.items() if b["parent"] == k]}


# A workbook that is not City data: the eight-row sheet that chapter 3 uses to show four kinds of column.
PRACTICE = dict(key="chapter-3-practice", title="Chapter 3 practice sheet", sheet="Practice",
                unit="One person in a small example written for Chapter 3",
                who="Eight people, written for Chapter 3 to show how nominal, ordinal, and ratio variables look in Excel. They are an illustration, not answers from a survey.",
                cols={"Housing": ("Nominal", "Renter, Homeowner, or Other. Text."), "StayInAustin": ("Ordinal", "Plans to stay in Austin, from Definitely No to Definitely Yes. Text."),
                      "Anxiety": ("Ordinal", "A self-rating from 0 to 10. Numbers, but a rating and not an amount."), "DistanceMiles": ("Ratio", "Distance of the person's home from downtown Austin, in miles.")},
                notes=["The same table is printed in Section 5 of Chapter 3, so every formula there can be typed on this sheet."])


def practice_frame():
    spec = importlib.util.spec_from_file_location("ch03", ROOT / "tools" / "chapters" / "ch03.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return pd.DataFrame(mod.MINI_SHEET)


def write_practice():
    """Writes the practice workbook, its csv and its codebook; returns the lines for the site page."""
    m, df = PRACTICE, practice_frame()
    key = m["key"]
    assert list(df.columns) == list(m["cols"])
    df.to_csv(OUT / f"{key}.csv", index=False, lineterminator="\n", encoding="utf-8")
    table = [["Variable", "Level", "Meaning"]] + [[c, *m["cols"][c]] for c in df.columns]
    write_xlsx(OUT / f"{key}.xlsx", df, m, [[m["title"], "", m["who"]], ["One row is", "", m["unit"]], ["Rows", "", len(df)], [None, None, None]] + table
               + [[None, None, None]] + [["Note", "", x] for x in m["notes"]] + [["Source", "", "Written for these readings. Not City of Austin data."]])
    md = [f"**One row is:** {m['unit'][0].lower() + m['unit'][1:]}.", "", f"**Who or what:** {m['who']}", "",
          "| Variable | Level | Meaning |", "|:---|:---|:---|"] + [f"| `{a}` | {b} | {c} |" for a, b, c in table[1:]]
    md += [""] + [f"- {x}" for x in m["notes"]] + ["", "**Source:** written for these readings. It is not City of Austin data."]
    (OUT / "codebooks" / f"{key}.md").write_text(f"# {m['title']}: codebook\n\nFiles: [`{key}.xlsx`](../{key}.xlsx), [`{key}.csv`](../{key}.csv). {len(df)} rows, {len(df.columns)} columns.\n\n"
                                                + "\n".join(md) + "\n", encoding="utf-8", newline="\n")
    kb = max(1, round((OUT / f"{key}.xlsx").stat().st_size / 1024))
    print(f"{key:16s} rows={len(df):>6d} cols={len(df.columns):2d} xlsx={kb}KB")
    return [f"## {m['title']} {{#{key}}}", "", f"[Download {key}.xlsx](datasets/{key}.xlsx) ({len(df)} rows, {kb} KB)", ""] + md + [""]


def cite(m):
    return f"{m['dept']}. (n.d.). {m['city']} [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026 from {PORTAL}{m['ids'][0]}"


def same_cells(path, wb):
    """True if the workbook already saved at path holds the same sheets and cell values as wb. An .xlsx file is a zip
    with timestamps, so saving the same data again changes its bytes. Skipping the save keeps git quiet when nothing changed."""
    if not path.exists():
        return False
    old = load_workbook(path)
    if old.sheetnames != wb.sheetnames:
        return False
    # a saved file gives back None for an empty string and a datetime for a date
    cells = lambda ws: [[c.date() if hasattr(c, "date") else (None if c == "" else c) for c in r] for r in ws.iter_rows(values_only=True)]
    return all(cells(old[n]) == cells(wb[n]) and [c.number_format for c in old[n][2]] == [c.number_format for c in wb[n][2]] for n in wb.sheetnames)


def write_xlsx(path, df, m, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = m["sheet"]
    ws.append(list(df.columns))
    for r in df.itertuples(index=False):
        ws.append([None if pd.isna(v) else (v.item() if hasattr(v, "item") else v) for v in r])
    for col in ws.iter_cols(min_row=2):
        if "Date" in str(ws.cell(1, col[0].column).value):  # real Excel dates, so sorting and charts work
            for c in col:
                c.value, c.number_format = date.fromisoformat(c.value), "yyyy-mm-dd"
    cb = wb.create_sheet("Codebook")
    for line in rows:
        cb.append(line)
    for sheet, widths in ((ws, [max(10, min(30, len(c) + 4)) for c in df.columns]), (cb, [22, 20, 90])):
        for i, w in enumerate(widths):
            sheet.column_dimensions[chr(65 + i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for row in cb.iter_rows():
        row[0].font = Font(bold=True)
        row[-1].alignment = Alignment(wrap_text=True, vertical="top")
    if not same_cells(path, wb):
        wb.save(path)


def main():
    (OUT / "codebooks").mkdir(parents=True, exist_ok=True)
    raw_n = len(read("bike_trips_2025_26.csv"))
    pop = trips().Minutes
    pop_n = len(pop)
    # The true values for the whole population of trips, which chapters 9 and 12 compare with the random sample.
    (OUT / "bike-population.json").write_text(json.dumps({"n": pop_n, "mean": round(pop.mean(), 4), "sd": round(pop.std(ddof=0), 4)}) + "\n", encoding="utf-8", newline="\n")
    fill = dict(pop=f"{pop_n:,}", long=f"{raw_n - pop_n:,}")
    _r, _p = restaurants(), inspection_pairs()
    fill.update(z0=f"{(_r.ZIP == 78705).sum():,}", z1=f"{(_r.ZIP == 78702).sum():,}", z2=f"{(_r.ZIP == 78704).sum():,}", z3=f"{(_p.ZIP == 78745).sum():,}")
    page, index = [], []
    for key, m in FILES.items():
        df = m["fn"]().reset_index(drop=True)
        assert list(df.columns) == list(m["cols"]), (key, list(df.columns))
        n = f"{len(df):,}"
        assert "parent" not in m or len(df) <= (194 if key == "restaurants-campus" else SMALL_N), key
        who = m["who"].format(n=n, parent_n=f"{len(FILES[m['parent']]['fn']()):,}" if "parent" in m else "", **fill)
        notes = [x.format(**fill) for x in m["notes"]]
        df.to_csv(OUT / f"{key}.csv", index=False, lineterminator="\n", encoding="utf-8")
        table = [["Variable", "Level", "Meaning"]] + [[c, *m["cols"][c]] for c in df.columns]
        blank = {c: int(df[c].isna().sum()) for c in df.columns}
        for t in table[1:]:
            if blank[t[0]]:
                t[2] += f" ({blank[t[0]]:,} blank.)"
        write_xlsx(OUT / f"{key}.xlsx", df, m, [[m["title"], "", who], ["One row is", "", m["unit"]], ["Rows", "", len(df)], [None, None, None]] + table
                   + [[None, None, None]] + [["Cleaning", "", x] for x in notes] + [["Source", "", cite(m)], ["Terms", "", f"Public data. City of Austin terms of use: {TERMS}"]])
        md = [f"**One row is:** {m['unit'][0].lower() + m['unit'][1:]}.", "", f"**Who or what:** {who}", "",
              "| Variable | Level | Meaning |", "|:---|:---|:---|"] + [f"| `{a}` | {b} | {c} |" for a, b, c in table[1:]]
        md += ["", "**What we changed:**", ""] + [f"- {x}" for x in notes] + ["", f"**Source:** {cite(m).replace(PORTAL + m['ids'][0], '<' + PORTAL + m['ids'][0] + '>')}"]
        (OUT / "codebooks" / f"{key}.md").write_text(f"# {m['title']}: codebook\n\nFiles: [`{key}.xlsx`](../{key}.xlsx), [`{key}.csv`](../{key}.csv). {n} rows, {len(df.columns)} columns. Frozen {FROZEN}.\n\n"
                                                    + "\n".join(md) + f"\n\n**Terms:** [City of Austin Open Data terms of use]({TERMS}).\n", encoding="utf-8", newline="\n")
        kb = max(1, round((OUT / f"{key}.xlsx").stat().st_size / 1024))
        page += [f"## {m['title']} {{#{key}}}", "", f"[Download {key}.xlsx](datasets/{key}.xlsx) ({n} rows, {kb} KB)", ""] + md + [""]
        index.append((key, m, n, len(df.columns), kb))
        print(f"{key:16s} rows={n:>6s} cols={len(df.columns):2d} xlsx={kb}KB csv={(OUT / (key + '.csv')).stat().st_size // 1024}KB")
    (OUT / "README.md").write_text("\n".join([
        "# Austin datasets for these readings", "", f"Teaching files made from the [City of Austin Open Data Portal](https://data.austintexas.gov), downloaded {FROZEN} and frozen so the numbers in the readings do not change.",
        "The City keeps updating its own copies. Each Excel file has a second sheet named Codebook.", "", "| Data | Codebook | One row is | Rows | City source |", "|:---|:---|:---|---:|:---|"]
        + [f"| [{m['title']}]({k}.xlsx) ([csv]({k}.csv)) | [codebook](codebooks/{k}.md) | {m['unit']} | {n} | [{m['city']}]({PORTAL}{m['ids'][0]}) |" for k, m, n, _, _ in index]
        + ["", f"**Terms.** The City offers these data free and without restriction ([terms of use]({TERMS})) and asks for credit to the City and the department. Do not try to identify any person in the data. The City makes no warranty about the data, and it does not endorse this site.",
           "", f"One file is not City data: [{PRACTICE['title']}]({PRACTICE['key']}.xlsx) ([csv]({PRACTICE['key']}.csv), [codebook](codebooks/{PRACTICE['key']}.md)), an eight-row example written for Chapter 3.",
           "", "Made by `tools/prepare_austin.py`. Do not edit these files by hand.", ""]), encoding="utf-8", newline="\n")
    head = ["---", 'title: "Data and codebooks"', 'description: "The Austin datasets used in these readings, with a codebook for each."', "---", "",
            "<!-- GENERATED by tools/prepare_austin.py. Do not edit by hand. -->", "",
            "These are the public Austin datasets used in the readings. Each one is an Excel file, and its second sheet is a codebook: what every column means and how it was measured.", "",
            f"Some files have thousands of rows. Each of those is followed by a small file of {SMALL_N} rows or fewer (194 for the places near campus), which is the one that Section 5 of a chapter (How to do it in Excel) asks you to open. A small file is one group from the full file (people aged 18 to 24, places near campus) or a random sample of it, and its codebook says which. Section 4 of a chapter uses the full file, so a small file's results differ from the chapter's numbers.", "",
            "The files come from the [City of Austin Open Data Portal](https://data.austintexas.gov). They were downloaded on December 21, 2026 and frozen, so your numbers will match the ones the readings give for each file. The City keeps updating its own copies.", "",
            "| Dataset | One row is | Rows |", "|:---|:---|---:|"] + [f"| [{m['title']}](#{k}) | {m['unit']} | {n} |" for k, m, n, _, _ in index] + ["",
            f"The City offers the data free and without restriction and asks for credit ([terms of use]({TERMS})). Do not use the data to try to identify anyone. The City does not vouch for these files or endorse this site.", ""]
    practice = write_practice()
    (ROOT / "datasets.qmd").write_text("\n".join(head + page + practice), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
