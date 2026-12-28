"""Compute every statistic used in the prose from data/*.csv.

Runs as a Quarto pre-render step (see _quarto.yml) and writes _variables.yml.
Chapters insert values with {{< var sleep.mean >}}. Standard library only.

Sources:
  data/sample.csv   small synthetic file inside the repository (demo chapter).
  datasets/         frozen Austin open-data files, in this repository (made by prepare_austin.py).
  external data     two side datasets kept OUTSIDE the repository, in ../external-data/ (or the folder
                    named by SOC317_EXTERNAL_DIR): mxmh/mxmh.arff and speed-dating/Speed Dating Data.csv.
                    See that folder's README for terms. Only summaries go to _variables.yml.
The site uses no class data. If the external folder is missing, for example on GitHub's
build server, this script prints a notice and exits 0 WITHOUT touching the committed
_variables.yml. For testing, set SOC317_EXTERNAL_DIR to an empty folder.
"""
import csv
import json
import math
import os
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sample.csv"
OUT = ROOT / "_variables.yml"
EXTERNAL_DIR = Path(os.environ.get("SOC317_EXTERNAL_DIR") or (ROOT.parent / "external-data"))



def col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def fmt(x, d=2):
    return f"{x:.{d}f}"


SOURCES = {
    "mxmh": {
        "cite": ("Rasgaitis, C. (2022). Music & Mental Health Survey Results. Kaggle. "
                 "Public domain (CC0)."),
        "url": "https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results",
        "short": "the Music & Mental Health Survey (Rasgaitis, 2022)",
    },
    "dating": {
        "cite": ("Fisman, R., Iyengar, S. S., Kamenica, E., & Simonson, I. (2006). Gender differences "
                 "in mate selection: Evidence from a speed dating experiment. Quarterly Journal of "
                 "Economics, 121(2), 673-697."),
        "url": "http://www.stat.columbia.edu/~gelman/arm/examples/speed.dating/",
        "short": "the Columbia speed-dating experiment (Fisman et al., 2006)",
    },
    "healthyhorns": {
        "cite": ("University Health Services, UT Austin (2024). Healthyhorns Issues Brief. "
                 "ACHA-NCHA III, fall 2023."),
        "url": "https://healthyhorns.utexas.edu/docs/IssuesBrief_MentalHealth_2024.pdf",
        "short": "the UT Healthyhorns Issues Briefs (fall 2023, n = 2,478 UT students)",
    },
}


AUSTIN = {
    # key: (file in datasets/, department, City title, City id, short name)
    "food": ("restaurants", "Austin Public Health", "Food Establishment Inspection Scores", "ecmv-9xxi", "the City of Austin's restaurant inspections"),
    "dogs": ("adopted-dogs", "Austin Animal Services", "Austin Animal Center Outcomes", "gsvs-ypi7", "the Austin Animal Center's adoption records"),
    "pets": ("pets-sample", "Austin Animal Services", "Austin Animal Center Outcomes", "gsvs-ypi7", "a random sample of the Austin Animal Center's adoptions"),
    "hoods": ("neighborhoods", "Austin Equity and Inclusion", "Levers of Economic Mobility Index (LEMI), 2026 release data", "q7j6-qjnj", "the City of Austin's neighborhood data"),
    "music": ("music-census", "Austin Arts, Culture, Music, and Entertainment", "2022 Music Census Details", "an3p-3yqx", "the 2022 Austin Music Census"),
    "trips": ("bike-trips", "Austin Transportation and Public Works", "Austin MetroBike Trips", "tyfh-5r8s", "a random sample of Austin MetroBike trips"),
    "days": ("bike-days", "Austin Transportation and Public Works", "Austin MetroBike Trips", "tyfh-5r8s", "Austin MetroBike trips, added up by day"),
    "daysample": ("bike-day-sample", "Austin Transportation and Public Works", "Austin MetroBike Trips", "tyfh-5r8s", "a random sample of days from Austin's MetroBike records"),
    "pairs": ("inspection-pairs", "Austin Public Health", "Food Establishment Inspection Scores", "ecmv-9xxi", "the City of Austin's restaurant inspections, two per place"),
    "breeds": ("dog-breeds", "Austin Animal Services", "Austin Animal Center Outcomes", "gsvs-ypi7", "random samples from the Austin Animal Center's adoption records"),
    "health": ("neighborhood-health", "Austin Equity and Inclusion", "Levers of Economic Mobility Index (LEMI), 2026 release data", "q7j6-qjnj", "the City of Austin's neighborhood data"),
    "crash": ("crash-victims", "Austin Transportation and Public Works, Vision Zero", "Austin Crash Report Data: Crash Victim Demographic Records", "xecs-rpy9", "the City of Austin's records of serious crash victims"),
    "years": ("crashes-by-year", "Austin Transportation and Public Works, Vision Zero", "Austin Crash Report Data: Crash Level Records", "y2wy-tgr5", "Austin crash records, added up by year"),
    # Small files (150 rows at most) for the "How to do it in Excel" sections. Section 4 uses the full files above.
    "food_s": ("restaurants-campus", "Austin Public Health", "Food Establishment Inspection Scores", "ecmv-9xxi", "the City of Austin's restaurant inspections in ZIP code 78705, near campus"),
    "zips": ("restaurants-two-zips", "Austin Public Health", "Food Establishment Inspection Scores", "ecmv-9xxi", "a small random sample of restaurant inspections in ZIP codes 78702 and 78704"),
    "dogs_s": ("adopted-dogs-small", "Austin Animal Services", "Austin Animal Center Outcomes", "gsvs-ypi7", "a small random sample of the Austin Animal Center's dog adoptions"),
    "pets_s": ("pets-small", "Austin Animal Services", "Austin Animal Center Outcomes", "gsvs-ypi7", "a small random sample of the Austin Animal Center's adoptions"),
    "hoods_s": ("neighborhoods-small", "Austin Equity and Inclusion", "Levers of Economic Mobility Index (LEMI), 2026 release data", "q7j6-qjnj", "a small random sample of Austin neighborhoods"),
    "music_s": ("music-census-18to24", "Austin Arts, Culture, Music, and Entertainment", "2022 Music Census Details", "an3p-3yqx", "the people aged 18 to 24 in the 2022 Austin Music Census"),
    "trips_s": ("bike-trips-small", "Austin Transportation and Public Works", "Austin MetroBike Trips", "tyfh-5r8s", "a small random sample of Austin MetroBike trips"),
    "pairs_s": ("inspection-pairs-small", "Austin Public Health", "Food Establishment Inspection Scores", "ecmv-9xxi", "a small random sample of restaurant inspections in ZIP code 78745, two per place"),
    "health_s": ("neighborhood-health-small", "Austin Equity and Inclusion", "Levers of Economic Mobility Index (LEMI), 2026 release data", "q7j6-qjnj", "a small random sample of Austin neighborhoods"),
}
for _k, (_f, _dept, _title, _id, _short) in AUSTIN.items():
    SOURCES[_k] = {"cite": f"{_dept}. (n.d.). {_title} [Data set]. City of Austin, Texas Open Data Portal. Retrieved December 21, 2026.",
                   "url": f"https://data.austintexas.gov/d/{_id}", "short": _short, "file": f"{_f}.xlsx"}


def parse_arff(path):
    """Read an ARFF file into a list of dicts of strings. Attribute names may be quoted,
    values may be quoted with single quotes, and ? means missing (stored as "")."""
    names, rows, in_data = [], [], False
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    data_lines = []
    for line in lines:
        t = line.strip()
        if not t or t.startswith("%"):
            continue
        if in_data:
            data_lines.append(t)
        elif t.upper().startswith("@ATTRIBUTE"):
            rest = t[len("@ATTRIBUTE"):].strip()
            if rest[0] in "'\"":
                name = rest[1:rest.index(rest[0], 1)]
            else:
                name = rest.split()[0]
            names.append(name)
        elif t.upper().startswith("@DATA"):
            in_data = True
    for rec in csv.reader(data_lines, quotechar="'", skipinitialspace=True):
        assert len(rec) == len(names), (len(rec), len(names))
        rows.append({k: ("" if v == "?" else v) for k, v in zip(names, rec)})
    return rows


def load_austin():
    """The frozen Austin files in datasets/ (public, in this repository; see datasets/README.md).
    data[key] is a list of dicts of strings (blank = ""), data[key + "_columns"] the column order.
    Row i of data[key] is Excel row i + 2 of the .xlsx file."""
    out = {}
    for key, (name, *_rest) in AUSTIN.items():
        with open(ROOT / "datasets" / f"{name}.csv", newline="", encoding="utf-8") as f:
            out[key] = list(csv.DictReader(f))
        out[key + "_columns"] = list(out[key][0].keys())
    # True size, mean and SD of all the trips that data["trips"] was drawn from.
    out["trips_pop"] = json.loads((ROOT / "datasets" / "bike-population.json").read_text(encoding="utf-8"))
    return out


def load_external(directory):
    """The Austin files plus the two side datasets kept outside the repository: "mxmh" and "dating".
    Returns None when the external folder is missing. Those rows stay in memory only."""
    d = Path(directory)
    mxmh_p, dating_p = d / "mxmh" / "mxmh.arff", d / "speed-dating" / "Speed Dating Data.csv"
    if not mxmh_p.is_file():
        return None
    data = load_austin()
    data["mxmh"] = parse_arff(mxmh_p)
    data["mxmh_columns"] = list(data["mxmh"][0].keys())
    data["dating"] = []
    if dating_p.is_file():
        # The speed-dating file is Windows-1252, not UTF-8 (byte 0x8e fails as UTF-8).
        with open(dating_p, newline="", encoding="cp1252") as f:
            data["dating"] = list(csv.DictReader(f))
    return data


def source_variables(data):
    """The per-dataset "About the data" family: src.NAME.cite / .url / .short / .n (and .file, .last for Austin files)."""
    out = {k: dict(v, n="2,478" if k == "healthyhorns" else commas(len(data[k]))) for k, v in SOURCES.items()}
    for k in AUSTIN:
        out[k]["last"] = str(len(data[k]) + 1)
    return out


def commas(x, d=0):
    return f"{x:,.{d}f}"


def plain(x):
    """Integers without a decimal point, otherwise two decimals."""
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def nm1_variables(days_vals):
    """Numbers for the "Why n - 1, and not n?" story in chapter 04 (top-level key nm1).

    Population: three friends who went to 0, 2 and 4 shows. Every possible sample of two,
    drawn with replacement (9 samples). Only the "days" SD pair below comes from data
    (days in the shelter, adopted dogs).
    """
    pop = [0, 2, 4]
    N = len(pop)
    mu = sum(pop) / N
    pop_var = sum((x - mu) ** 2 for x in pop) / N
    out = {"pop_mean": plain(mu), "pop_var": f"{pop_var:.2f}", "pop_N": str(N)}
    sum_n, sum_n1, rows = 0.0, 0.0, []
    for i, (a, b) in enumerate(((a, b) for a in pop for b in pop), start=1):
        m = (a + b) / 2
        ss = (a - m) ** 2 + (b - m) ** 2
        ss_true = (a - mu) ** 2 + (b - mu) ** 2  # distances from the TRUE mean
        assert ss_true >= ss
        sum_n += ss / 2
        sum_n1 += ss / 1
        out[f"r{i}"] = {"a": str(a), "b": str(b), "mean": plain(m), "ss": plain(ss),
                        "vn": plain(ss / 2), "vn1": plain(ss / 1),
                        "ss_true": plain(ss_true)}
        rows.append(ss)
    k = len(rows)
    out["n_samples"] = str(k)
    out["avg_ss"] = f"{sum(rows) / k:.2f}"
    out["avg_vn"] = f"{sum_n / k:.2f}"
    out["avg_vn1"] = f"{sum_n1 / k:.2f}"
    # The claims in the prose, checked here so the page cannot drift from the arithmetic.
    assert k == 9 and abs(sum_n / k - 4 / 3) < 1e-12 and abs(sum_n1 / k - 8 / 3) < 1e-12
    assert abs(pop_var - 8 / 3) < 1e-12 and abs(sum_n1 / k - pop_var) < 1e-12

    # The five-friend list: distances add to 0, so the last one is forced.
    lst = [1, 2, 3, 6, 8]
    m = st.mean(lst)
    dist = [x - m for x in lst]
    assert m == 4 and dist == [-3, -2, -1, 2, 4] and sum(dist) == 0
    assert -sum(dist[:-1]) == dist[-1] == 4
    ssq = sum(d * d for d in dist)
    out["list"] = {
        "sd_s": f"{math.sqrt(ssq / (len(lst) - 1)):.2f}",
        "sd_p": f"{math.sqrt(ssq / len(lst)):.2f}",
        "var_s": f"{ssq / (len(lst) - 1):.2f}",
        "var_p": f"{ssq / len(lst):.2f}",
        "n": str(len(lst)),
    }
    # Practice and check-yourself: population SD of 2, 4, 6.
    out["check_pop_sd"] = f"{st.pstdev([2, 4, 6]):.2f}"
    assert out["check_pop_sd"] == "1.63" and st.stdev([2, 4, 6]) == 2
    # Exercise: population SD of 3, 5, 7, 9.
    out["ex_pop_sd"] = f"{st.pstdev([3, 5, 7, 9]):.2f}"
    assert out["ex_pop_sd"] == "2.24"

    # Days in the shelter, both ways.
    out["days"] = {
        "sd_s": f"{st.stdev(days_vals):.2f}",
        "sd_p": f"{st.pstdev(days_vals):.2f}",
        "n": commas(len(days_vals)),
    }

    # Hypothetical bar: nine customers with $50,000 each, one with $1 billion.
    bar = [50_000] * 9 + [1_000_000_000]
    out["bar"] = {"n": str(len(bar)), "mean": commas(st.mean(bar)),
                  "median": commas(st.median(bar)), "usual": commas(50_000),
                  "rich": commas(1_000_000_000), "mean_before": commas(50_000)}
    return out


def check_one(num):
    """python tools/compute.py --only 07 : run one chapter's module (it redraws its figures), print its numbers, and list
    shortcodes in the chapter and practice set that have no value. Does not write _variables.yml."""
    import importlib.util
    import re
    data = load_external(EXTERNAL_DIR)
    path = ROOT / "tools" / "chapters" / f"ch{num}.py"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = {f"ch{num}": mod.variables(data), "src": source_variables(data),
           "nm1": nm1_variables([float(r["DaysInShelter"]) for r in data["dogs"]])}
    print(json.dumps(res[f"ch{num}"], indent=1, ensure_ascii=False))
    bad = []
    for page in list((ROOT / "chapters").glob(f"{num}-*.qmd")) + list((ROOT / "exercises").glob(f"{num}-*.qmd")):
        for key in re.findall(r"\{\{< var ([\w.]+) >\}\}", page.read_text(encoding="utf-8")):
            node = res
            for part in key.split("."):
                node = node.get(part) if isinstance(node, dict) else None
            if not isinstance(node, str):
                bad.append(f"{page.name}: {key}")
    print("UNRESOLVED:", sorted(set(bad)) or "none")
    return 1 if bad else 0


def chapter_variables(data):
    """Per-chapter numbers. Each file tools/chapters/chNN.py defines variables(data) -> dict, where
    `data` is the dict from load_external() (public datasets only). Its result is stored under the
    top-level key chNN, so a chapter uses {{< var chNN.some.key >}}. Values must be strings or
    nested dicts of strings, and must be SUMMARIES ONLY: never a row. One file per chapter keeps
    chapters from editing this script."""
    import importlib.util
    out = {}
    for mod_path in sorted((ROOT / "tools" / "chapters").glob("ch[0-9][0-9].py")):
        spec = importlib.util.spec_from_file_location(mod_path.stem, mod_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res = mod.variables(data)
        assert isinstance(res, dict), mod_path.name
        out[mod_path.stem] = res
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252, which has no minus sign
    if len(sys.argv) == 3 and sys.argv[1] == "--only":
        return check_one(sys.argv[2])
    data = load_external(EXTERNAL_DIR)
    if data is None:
        print(f"compute.py: NOTICE: external data not found in {EXTERNAL_DIR}. "
              f"Leaving the committed {OUT.name} unchanged.")
        return 0
    with open(SRC, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    header = list(rows[0].keys())
    n = len(rows)
    last = n + 1  # header is row 1
    out = {"n": str(n), "sqrt_n": fmt(math.sqrt(n)), "last_row": str(last)}

    for name in ("sleep_hours", "work_hours", "commute_min"):
        vals = [float(r[name]) for r in rows]
        key = name.split("_")[0]
        letter = col_letter(header.index(name))
        rng = f"{letter}2:{letter}{last}"
        sd = st.stdev(vals)
        out[key] = {
            "mean": fmt(st.mean(vals)),
            "median": fmt(st.median(vals)),
            "sd": fmt(sd),
            "se": fmt(sd / math.sqrt(n), 3),
            "min": fmt(min(vals), 1),
            "max": fmt(max(vals), 1),
            "col": letter,
            "range": rng,
        }

    a = [float(r["sleep_hours"]) for r in rows]
    b = [float(r["work_hours"]) for r in rows]
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    out["r_sleep_work"] = fmt(num / den)

    housing = [r["housing"] for r in rows]
    top = max(sorted(set(housing)), key=housing.count)  # sorted: ties break the same way every run
    out["housing_top"] = top.lower()
    out["housing_top_pct"] = fmt(100 * housing.count(top) / n, 0)

    # Excel formulas built from the real column positions
    s, w = out["sleep"]["range"], out["work_hours".split("_")[0]]["range"]
    out["formula"] = {
        "mean": f"=AVERAGE({s})",
        "median": f"=MEDIAN({s})",
        "sd": f"=STDEV.S({s})",
        "n": f"=COUNT({s})",
        "se": f"=STDEV.S({s})/SQRT(COUNT({s}))",
        "correl": f"=CORREL({s},{w})",
    }

    lines = ["# GENERATED by tools/compute.py. Do not edit by hand."]

    def emit(d, indent=0):
        for k, v in d.items():
            pad = "  " * indent
            if isinstance(v, dict):
                lines.append(f"{pad}{k}:")
                emit(v, indent + 1)
            else:
                if '"' in str(v):
                    raise ValueError(f'{k}: write &quot; instead of a straight quote, or the YAML breaks: {v}')
                lines.append(f'{pad}{k}: "{v}"')

    out["src"] = source_variables(data)
    out["nm1"] = nm1_variables([float(r["DaysInShelter"]) for r in data["dogs"]])
    out.update(chapter_variables(data))
    emit(out)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"compute.py: wrote {OUT.name} from {SRC.name} (n={n}) and the external data "
          f"(summaries only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
