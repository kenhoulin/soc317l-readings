"""Compute every statistic used in the prose from data/*.csv.

Runs as a Quarto pre-render step (see _quarto.yml) and writes _variables.yml.
Chapters insert values with {{< var sleep.mean >}}. Standard library only.

Two sources:
  data/sample.csv   small synthetic file inside the repository (demo chapter).
  class survey      row-level data kept OUTSIDE the repository, in ../survey/data/:
                    class_survey.csv if it exists, else class_survey_placeholder.csv.
                    Only summaries (counts, means, medians, SDs, min, max, percentages)
                    are written to _variables.yml. Never a row or a list of answers.

If no class survey file exists (for example on GitHub's build server), this script
prints a notice and exits 0 WITHOUT touching the committed _variables.yml.
For testing, set SOC317_SURVEY_DIR to another folder (for example an empty one)
to make the script look for the class files there instead.
"""
import csv
import math
import os
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sample.csv"
OUT = ROOT / "_variables.yml"
SURVEY_DIR = Path(os.environ.get("SOC317_SURVEY_DIR") or (ROOT.parent / "survey" / "data"))
CLASS_REAL = SURVEY_DIR / "class_survey.csv"
CLASS_PLACEHOLDER = SURVEY_DIR / "class_survey_placeholder.csv"

FOOTBALL_ORDER = ["Not at all", "A little", "Somewhat", "A lot"]


# Column letters on the Data sheet of the Lab 3 workbook (keep in step with the lab spec).
LAB3_COLUMNS = {"shows": "B", "rent": "C"}

def col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def fmt(x, d=2):
    return f"{x:.{d}f}"


def find_class_file():
    """Return (path, is_placeholder) or (None, None)."""
    if CLASS_REAL.is_file():
        return CLASS_REAL, False
    if CLASS_PLACEHOLDER.is_file():
        return CLASS_PLACEHOLDER, True
    return None, None


def commas(x, d=0):
    return f"{x:,.{d}f}"


def plain(x):
    """Integers without a decimal point, otherwise two decimals."""
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def summarize(vals, d=2, money=False):
    """Summary numbers only, as display strings. Takes a list of numbers (blanks removed)."""
    n = len(vals)
    m = st.mean(vals)
    ss = sum((v - m) ** 2 for v in vals)
    var = ss / (n - 1)
    f = (lambda x: commas(x, d)) if money else (lambda x: f"{x:.{d}f}")
    return {
        "n": str(n),
        "n_minus_1": str(n - 1),
        "sum": f(sum(vals)),
        "mean": f(m),
        "median": f(st.median(vals)),
        "ss": f(ss),
        "var": f(var),
        "sd": f(math.sqrt(var)),
        "min": f(min(vals)),
        "max": f(max(vals)),
        "range": f(max(vals) - min(vals)),
    }


def class_variables(path, is_placeholder):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    header = list(rows[0].keys())
    n_all = len(rows)
    last = n_all + 1
    cls = {
        "placeholder": "yes" if is_placeholder else "no",
        "n": str(n_all),
        "last_row": str(last),
    }
    if is_placeholder:
        cls["notice"] = ("These numbers come from made-up placeholder data until the class "
                         "survey closes. They describe no real students.")
    else:
        cls["notice"] = (f"These numbers come from the anonymous class survey ({n_all} responses). "
                         "Blank answers are left out of each calculation.")

    def numbers(col):
        return [float(r[col]) for r in rows if r[col].strip() != ""]

    # shows: whole numbers, usually skewed
    shows = numbers("shows")
    sh = summarize(shows, 2)
    sh["min"], sh["max"], sh["range"], sh["sum"] = (plain(min(shows)), plain(max(shows)),
                                                    plain(max(shows) - min(shows)), plain(sum(shows)))
    sh["median"] = plain(st.median(shows))
    counts = {}
    for v in shows:
        counts[v] = counts.get(v, 0) + 1
    top = max(counts.values())
    modes = sorted(v for v, c in counts.items() if c == top)
    sh["mode"] = " and ".join(plain(v) for v in modes)
    sh["mode_n"] = str(top)
    sh["n_modes"] = str(len(modes))
    sh["n_zero"] = str(counts.get(0.0, 0))
    mean_raw, med_raw = st.mean(shows), st.median(shows)
    sh["n_above_mean"] = str(sum(1 for v in shows if v > mean_raw))
    sh["compare"] = ("above" if mean_raw - med_raw > 0.005 else
                     "below" if med_raw - mean_raw > 0.005 else "about the same as")
    if mean_raw <= med_raw:
        print("compute.py: WARNING: shows mean is not above the median. "
              "Review the prose in chapters/04-center-spread.qmd.", file=sys.stderr)
    # The Excel section shows the formulas students type in the Lab 3 workbook, whose Data
    # sheet has a fixed layout (labs/03-center-spread/spec.toml): shows in B, rent in C.
    letter = LAB3_COLUMNS["shows"]
    sh["col"] = letter
    sh["range_cells"] = f"Data!${letter}$2:${letter}${last}"
    sh["sd_pop"] = f"{st.pstdev(shows):.2f}"
    cls["shows"] = sh
    cls["_shows_vals"] = shows

    # rent: some blanks, a few very high values
    rent_vals = numbers("rent")
    rt = summarize(rent_vals, 0, money=True)
    rt["n_blank"] = str(n_all - len(rent_vals))
    rt["col"] = LAB3_COLUMNS["rent"]
    rt["range_cells"] = f"Data!${rt['col']}$2:${rt['col']}${last}"
    cls["rent"] = rt

    # Publish only what a page uses. Every extra summary (especially a minimum or maximum,
    # which is one student's answer) is a small disclosure, so nothing is computed "just in case".

    # area: nominal. Mode only.
    areas = [r["area"] for r in rows if r["area"].strip() != ""]
    ac = {a: areas.count(a) for a in sorted(set(areas))}
    atop = max(ac, key=lambda a: ac[a])
    cls["area"] = {
        "n": str(len(areas)),
        "mode": atop,
        "mode_n": str(ac[atop]),
        "mode_pct": f"{100 * ac[atop] / len(areas):.0f}",
        "n_categories": str(len(ac)),
    }

    # football_care: ordinal. Median and mode by position in the ordering.
    fc = [r["football_care"] for r in rows if r["football_care"].strip() != ""]
    order = {c: i for i, c in enumerate(FOOTBALL_ORDER)}
    srt = sorted(fc, key=lambda c: order[c])
    k = len(srt)
    lo_c, hi_c = srt[(k - 1) // 2], srt[k // 2]
    fcc = {c: fc.count(c) for c in FOOTBALL_ORDER}
    ftop = max(FOOTBALL_ORDER, key=lambda c: fcc[c])
    cls["football"] = {
        "n": str(k),
        "median": lo_c if lo_c == hi_c else f"between {lo_c} and {hi_c}",
        "mode": ftop,
        "mode_n": str(fcc[ftop]),
    }

    # Excel formulas built from the real column positions (shows, rent)
    s = sh["range_cells"]
    r = rt["range_cells"]
    cls["formula"] = {
        "mean": f"=AVERAGE({s})",
        "median": f"=MEDIAN({s})",
        "mode": f"=MODE.SNGL({s})",
        "range": f"=MAX({s})-MIN({s})",
        "sd": f"=STDEV.S({s})",
        "var": f"=VAR.S({s})",
        "n": f"=COUNT({s})",
        "rent_mean": f"=AVERAGE({r})",
        "rent_count": f"=COUNT({r})",
        "rent_rows": f"=ROWS({r})",
    }
    # Every formula again with each $ written as &#36;, for use inside <code> in a table or list.
    # Pandoc reads "$B$2:$B$" as TeX math and turns the cell into italic math; an entity is
    # never read as math, and the browser shows the same text.
    cls["formula_html"] = {k: v.replace("$", "&#36;") for k, v in cls["formula"].items()}
    return cls


def nm1_variables(shows_vals):
    """Numbers for the "Why n - 1, and not n?" story in chapter 04 (top-level key nm1).

    Population: three friends who went to 0, 2 and 4 shows. Every possible sample of two,
    drawn with replacement (9 samples). Nothing here comes from the class survey except the
    class `shows` SD pair, which is a summary only.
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

    # Class shows, both ways (summary numbers only).
    out["shows"] = {
        "sd_s": f"{st.stdev(shows_vals):.2f}",
        "sd_p": f"{st.pstdev(shows_vals):.2f}",
        "n": str(len(shows_vals)),
    }

    # Hypothetical bar: nine customers with $50,000 each, one with $1 billion.
    bar = [50_000] * 9 + [1_000_000_000]
    out["bar"] = {"n": str(len(bar)), "mean": commas(st.mean(bar)),
                  "median": commas(st.median(bar)), "usual": commas(50_000),
                  "rich": commas(1_000_000_000), "mean_before": commas(50_000)}
    return out


def main():
    class_path, is_placeholder = find_class_file()
    if class_path is None:
        print(f"compute.py: NOTICE: no class survey file found in {SURVEY_DIR}. "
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
                lines.append(f'{pad}{k}: "{v}"')

    out["cls"] = class_variables(class_path, is_placeholder)
    out["nm1"] = nm1_variables(out["cls"].pop("_shows_vals"))
    emit(out)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    kind = "PLACEHOLDER class data" if is_placeholder else "class data"
    print(f"compute.py: wrote {OUT.name} from {SRC.name} (n={n}) and {kind} "
          f"({class_path.name}, summaries only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
