"""Scan the rendered site (_site) for common problems. Exit 1 if any are found.

Checks: images without alt, pages without lang, broken internal links (files
and #anchors), unresolved {{< var shortcodes, empty Shortcode spans and ?var: placeholders, and "TODO" / "coming soon"
outside stub chapters (pages containing a .stub-note element), and data files:
the site must not contain any .csv/.tsv/.xls/.xlsx file except those listed in
ALLOWED_DATA_FILES (privacy: no row-level data from any dataset on the public site).
PDFs: every page in chapters/ and exercises/ must carry its "Download PDF" link
(a.pdf-download) and the light/dark switch and the hide/show menu button, and when PDFs were built (any .pdf under chapters/ or exercises/, or the
CI environment variable is set) every such page must have a PDF of at least 10 KB and one page.
No PDF there may link to a file on the computer that built it (/URI (file:).
Accessibility, checked in the static HTML (what site-ui-body.html repairs in the browser, such as
Quarto's role="navigation" on links, is not checked): duplicate ids; in <main>, an image with empty
alt, alt over 400 characters or equal to the figure caption, a header row whose first cell is empty,
vague link text ("here", "codebook", ...) and one link text used for two targets; a table inside a
<legend>; a check-yourself form control without a label; a numeric check-yourself question whose key
is not a whole number, has a tolerance of 0.01 or less and does not say how to round (or "Give the exact value.").
For questions specifying one to three decimals, flag tolerances over half the last decimal place.
Standard library only. Usage: python tools/check_site.py [site_dir]
"""
import csv
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"

# Data files allowed in the built site, as paths relative to _site (posix style).
# Only the frozen public Austin files made by tools/prepare_austin.py. Never class data.
ALLOWED_DATA_FILES = {p.relative_to(ROOT).as_posix() for p in (ROOT / "datasets").glob("*.xlsx")}
DATA_SUFFIXES = {".csv", ".tsv", ".xls", ".xlsx"}

MAX_ALT = 400
VAGUE_LINK_TEXT = {"here", "this", "link", "click here", "download the file", "codebook"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
             "source", "track", "wbr"}


def squash(parts):
    return " ".join("".join(parts).split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.links = []      # (tag, url)
        self.ids = set()
        self.imgs_no_alt = []
        self.text = []
        self.stub = False
        self.pdf_link = None
        self.pdf_link_bad = False
        self.color_toggle = False
        self.sidebar_btn = False
        self._skip = 0
        # accessibility checks
        self.open = []       # open elements, innermost last: (tag, record or None)
        self.id_seen = set()
        self.dup_ids = []
        self.empty_alt = []
        self.alts = []       # (src, alt) of images in <main>
        self.links_text = [] # (visible text, href) of links in <main>
        self.tables_in_legend = 0
        self.empty_headers = 0
        self.caption_alts = []  # src of images whose alt repeats the caption
        self.controls = []   # (attrs, wrapped in <label>) inside check-yourself blocks
        self.label_for = set()
        self.checks = []     # numeric check-yourself blocks

    def inside(self, tag):
        return any(t == tag for t, _ in self.open)

    def records(self, kind):
        return [r for _, r in self.open if r and r["kind"] == kind]

    def a11y_start(self, tag, a, cls):
        record = None
        # Quarto writes each light/dark stylesheet <link> twice over with one id: not ours to change.
        if "id" in a and not (tag == "link" and "quarto-color-scheme" in cls):
            if a["id"] in self.id_seen:
                self.dup_ids.append(a["id"])
            self.id_seen.add(a["id"])
        in_main = tag == "main" or self.inside("main")
        if tag == "img" and in_main:
            alt = a.get("alt")
            src = a.get("src", "?")
            if src.startswith("data:"):
                src = src[:40] + "..."
            if alt is not None:
                if not alt.strip():
                    self.empty_alt.append(src)
                self.alts.append((src, alt))
                for figure in self.records("figure"):
                    figure["imgs"].append((src, alt))
        if (tag == "a" and a.get("href") and in_main and not self.inside("nav")
                and "footnote-back" not in cls):
            record = {"kind": "a", "href": a["href"], "text": []}
        elif tag == "figure" and in_main:
            record = {"kind": "figure", "imgs": [], "caption": []}
        elif tag == "figcaption":
            record = {"kind": "figcaption"}
        elif tag == "table":
            if self.inside("legend"):
                self.tables_in_legend += 1
        elif tag == "tr" and in_main and self.inside("thead"):
            record = {"kind": "tr", "cells": 0, "first": [], "open": False}
        elif tag in ("th", "td") and self.records("tr"):
            self.records("tr")[-1]["cells"] += 1
            record = {"kind": "cell"}
        elif "check-yourself" in cls:
            record = {"kind": "check", "type": a.get("data-type"), "answer": a.get("data-answer"),
                      "tolerance": a.get("data-tolerance"), "id": a.get("id", "?"), "question": []}
            if record["type"] == "num":
                self.checks.append(record)
        elif "cy-more" in cls:
            record = {"kind": "question"}
        elif tag == "legend":
            record = {"kind": "question"}
        if tag == "label" and a.get("for"):
            self.label_for.add(a["for"])
        if (tag in ("input", "select", "textarea") and self.records("check")
                and a.get("type") not in ("hidden", "button", "submit", "reset")):
            self.controls.append((a, self.inside("label")))
        # an image or a named element also counts as content of a header cell
        if tag in ("img", "math", "svg"):
            self.cell_content(a.get("alt") or (tag if tag != "img" else ""))
        if tag not in VOID_TAGS:
            self.open.append((tag, record))

    def a11y_end(self, tag):
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                closed = self.open[i:]
                del self.open[i:]
                for _, r in reversed(closed):
                    if r:
                        self.a11y_close(r)
                return

    def a11y_close(self, r):
        if r["kind"] == "a":
            self.links_text.append((squash(r["text"]), r["href"]))
        elif r["kind"] == "tr":
            if r["cells"] and not squash(r["first"]):
                self.empty_headers += 1
        elif r["kind"] == "figure":
            # captions start "Figure 3. ": compare the text after the number
            caption = re.sub(r"^Figure \d+\w*\.\s*", "", squash(r["caption"])).rstrip(".").casefold()
            for src, alt in r["imgs"]:
                if caption and " ".join(alt.split()).rstrip(".").casefold() == caption:
                    self.caption_alts.append(src)

    def cell_content(self, data):
        rows = self.records("tr")
        if rows and rows[-1]["cells"] == 1 and self.records("cell"):
            rows[-1]["first"].append(data)

    def a11y_data(self, data):
        if self.inside("annotation"):   # TeX source inside MathML, never shown
            return
        for link in self.records("a"):
            link["text"].append(data)
        if self.records("figcaption"):
            for figure in self.records("figure")[-1:]:
                figure["caption"].append(data)
        self.cell_content(data)
        if self.records("question"):
            for check in self.records("check"):
                check["question"].append(data)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        cls = (a.get("class") or "").split()
        if tag == "a" and "pdf-download" in cls:
            self.pdf_link = a.get("href")
            if "download" not in a or not a.get("aria-label"):
                self.pdf_link_bad = True
        if "quarto-color-scheme-toggle" in cls:
            self.color_toggle = True
        if tag == "button" and a.get("id") == "sidebar-toggle-btn" and a.get("aria-controls") and "aria-expanded" in a:
            self.sidebar_btn = True
        if "stub-note" in cls:
            self.stub = True
        if tag == "img" and a.get("alt") is None:
            self.imgs_no_alt.append(a.get("src", "?"))
        for tag_name, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
            if tag == tag_name and a.get(attr):
                self.links.append((tag, a[attr]))
        if tag in ("script", "style"):
            self._skip += 1
        self.a11y_start(tag, a, cls)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        self.a11y_end(tag)

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)
            self.a11y_data(data)


def parse(path):
    p = Page()
    raw = path.read_text(encoding="utf-8")
    p.feed(raw)
    p.raw = raw
    return p


def pdf_pages(path):
    return len(re.findall(rb"/Type\s*/Page[^s]", path.read_bytes()))


def link_target(page, url):
    """Where a link goes, so that two spellings of one address compare equal."""
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return url
    path = unquote(parts.path)
    if not path:
        target = page
    else:
        target = (SITE / path.lstrip("/")) if path.startswith("/") else (page.parent / path)
        target = target.resolve()
        if target.is_dir():
            target = target / "index.html"
    return f"{target}?{parts.query}#{unquote(parts.fragment)}"


def number(value):
    try:
        return float((value or "").strip())
    except ValueError:
        return None


def accessibility_problems(f, rel, p):
    found = []
    for i in sorted(set(p.dup_ids)):
        found.append(f"{rel}: duplicate id: {i}")
    for src in p.empty_alt:
        found.append(f"{rel}: image with empty alt text: {src}")
    for src, alt in p.alts:
        if len(alt) > MAX_ALT:
            found.append(f"{rel}: alt text is {len(alt)} characters (limit {MAX_ALT}): {src}")
    for src in p.caption_alts:
        found.append(f"{rel}: alt text repeats the figure caption: {src}")
    for _ in range(p.tables_in_legend):
        found.append(f"{rel}: table inside a <legend>")
    for _ in range(p.empty_headers):
        found.append(f"{rel}: table header row with an empty first cell")

    for a, wrapped in p.controls:
        if not (wrapped or a.get("aria-label") or a.get("aria-labelledby") or a.get("id") in p.label_for):
            found.append(f"{rel}: check-yourself form control without a label: "
                         f"{a.get('id') or a.get('name') or '?'}")

    targets = {}
    for text, href in p.links_text:
        key = text.casefold()
        if key in VAGUE_LINK_TEXT:
            found.append(f"{rel}: vague link text '{text}' -> {href}")
        elif text and not re.match(r"(https?://|www\.)\S+$", text, re.I):
            targets.setdefault(key, (text, {}))[1].setdefault(link_target(f, href), href)
    for text, urls in targets.values():
        if len(urls) > 1:
            found.append(f"{rel}: link text '{text}' goes to different places: {', '.join(urls.values())}")

    for c in p.checks:
        key, tolerance = number(c["answer"]), number(c["tolerance"])
        question = squash(c["question"])
        if key is None:
            found.append(f"{rel}: numeric check {c['id']}: key is not a number: {c['answer']!r}")
        elif (not key.is_integer() and tolerance is not None and tolerance <= 0.01
              # word starts only, so that "around" does not count as rounding advice
              and not re.search(r"\b(round|decimal|exact)", question, re.I)):
            found.append(f"{rel}: numeric check {c['id']}: key {c['answer']} with tolerance {c['tolerance']} "
                         f"and no rounding instruction: {question}")
        rounding = re.search(r"\bto (one|two|three|[123]) decimals?\b", question.lower())
        if rounding and tolerance is not None:
            precision = rounding.group(1)
            places = int(precision) if precision.isdigit() else {"one": 1, "two": 2, "three": 3}[precision]
            limit = 0.5 / 10**places
            if tolerance > limit:
                found.append(f"{rel}: numeric check {c['id']}: tolerance {tolerance} exceeds {limit} "
                             f"for {places} decimal place(s)")
    return found


# The most data rows a file may have if a chapter's "How to do it in Excel" section, or a practice set, asks students to
# open it. Longer files are for Section 4 only and get a small file beside them (tools/prepare_austin.py, SMALL_N).
MAX_STUDENT_ROWS = 150
ROW_CAP_EXCEPTIONS = {"restaurants-campus": 194}   # every place in the campus ZIP code, kept complete


def student_file_problems():
    """Checks made on the sources, not on _site: no long spreadsheet in an Excel section or a practice set, and every
    Excel file in datasets/ has its .csv twin and its codebook."""
    out = []
    data = ROOT / "datasets"
    rows = {}
    for x in sorted(data.glob("*.xlsx")):
        twin, book = x.with_suffix(".csv"), data / "codebooks" / (x.stem + ".md")
        if not twin.exists() or not book.exists():
            out.append(f"datasets/{x.name}: missing {twin.name} or codebooks/{book.name} (run tools/prepare_austin.py)")
            continue
        with open(twin, newline="", encoding="utf-8") as fh:
            rows[x.stem] = sum(1 for _ in csv.reader(fh)) - 1
    link = re.compile(r"\]\((?:\.\./)?datasets/([\w-]+)\.xlsx\)")
    for page in sorted((ROOT / "chapters").glob("[0-9][0-9]-*.qmd")) + sorted((ROOT / "exercises").glob("[0-9][0-9]-*.qmd")):
        text = page.read_text(encoding="utf-8")
        if page.parent.name == "chapters":
            m = re.search(r"^## 5\. .*?(?=^## 6\. )", text, re.S | re.M)
            if not m:
                continue
            if "How to do it in Excel" not in m.group(0).splitlines()[0]:
                out.append(f"chapters/{page.name}: section 5 is not 'How to do it in Excel', so its files were not checked")
            text = m.group(0)
        for name in sorted(set(link.findall(text))):
            cap = ROW_CAP_EXCEPTIONS.get(name, MAX_STUDENT_ROWS)
            if name not in rows:
                out.append(f"{page.parent.name}/{page.name}: links datasets/{name}.xlsx, which does not exist")
            elif rows[name] > cap:
                where = "its Excel section" if page.parent.name == "chapters" else "the practice set"
                out.append(f"{page.parent.name}/{page.name}: {where} asks students to open {name}.xlsx, which has {rows[name]:,} rows "
                           f"(the limit is {cap}). Use a small file: see SMALL_N in tools/prepare_austin.py")
    return out


def main():
    # messages quote page text, which the Windows console encoding cannot always show
    sys.stdout.reconfigure(errors="replace")
    if not SITE.is_dir():
        print(f"ERROR: {SITE} not found. Run quarto render first.")
        return 1
    files = sorted(SITE.rglob("*.html"))
    pages = {f: parse(f) for f in files}
    problems = student_file_problems()

    for f in sorted(SITE.rglob("*")):
        if f.is_file() and f.suffix.lower() in DATA_SUFFIXES:
            rel = f.relative_to(SITE).as_posix()
            if rel not in ALLOWED_DATA_FILES:
                problems.append(f"{rel}: data file in the built site (not in ALLOWED_DATA_FILES)")

    pdf_sections = ("chapters", "exercises")
    pdfs_built = bool(os.environ.get("CI"))
    for sec in pdf_sections:
        for f in sorted(SITE.joinpath(sec).rglob("*.pdf")):
            pdfs_built = True
            if re.search(rb"/URI\s*\(file:", f.read_bytes()):
                problems.append(f"{f.relative_to(SITE).as_posix()}: PDF links to a local file (/URI (file:...))")
    pdf_pages_seen = [f for f in files if f.parent.name in pdf_sections and f.parent.parent == SITE
                      and not f.name.startswith("_")]
    for f in pdf_pages_seen:
        rel = f.relative_to(SITE).as_posix()
        p = pages[f]
        want = f.stem + ".pdf"
        if p.pdf_link != want:
            problems.append(f"{rel}: missing the Download PDF link (a.pdf-download href={want}); found {p.pdf_link!r}")
        elif p.pdf_link_bad:
            problems.append(f"{rel}: Download PDF link needs the download attribute and an aria-label")
        if not p.color_toggle:
            problems.append(f"{rel}: missing the light/dark switch (.quarto-color-scheme-toggle)")
        if not p.sidebar_btn:
            problems.append(f"{rel}: missing the hide/show menu button (#sidebar-toggle-btn)")
        pdf = f.with_suffix(".pdf")
        if pdfs_built:
            if not pdf.exists():
                problems.append(f"{rel}: PDF not built ({pdf.name} is missing)")
            elif pdf.stat().st_size < 10_000:
                problems.append(f"{pdf.relative_to(SITE).as_posix()}: PDF is only {pdf.stat().st_size} bytes (blank?)")
            elif pdf_pages(pdf) < 1 or not pdf.read_bytes().startswith(b"%PDF"):
                problems.append(f"{pdf.relative_to(SITE).as_posix()}: PDF has no pages or is not a PDF")

    for f, p in pages.items():
        rel = f.relative_to(SITE).as_posix()
        if not p.lang:
            problems.append(f"{rel}: <html> has no lang attribute")
        for src in p.imgs_no_alt:
            problems.append(f"{rel}: image without alt text: {src}")
        problems.extend(accessibility_problems(f, rel, p))

        text = " ".join(p.text)
        if re.search(r"\{\{(<|&lt;|%)", p.raw):
            problems.append(f"{rel}: unresolved shortcode ({{{{< ... >}}}}) in text")
        if re.search(r"""data-__quarto_custom_type=["']Shortcode""", p.raw):
            problems.append(f"{rel}: shortcode left unfilled (empty Shortcode span): a value is missing from the text")
        if "?var:" in p.raw:
            problems.append(f"{rel}: value not found by Quarto (?var:...): " + re.search(r"\?var:[\w.]*", p.raw).group(0))
        if not p.stub:
            if re.search(r"\bTODO\b", text):
                problems.append(f"{rel}: contains TODO")
            if re.search(r"coming soon", text, re.I):
                problems.append(f"{rel}: contains 'coming soon' outside a stub chapter")

        for tag, url in p.links:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc or url.startswith(("mailto:", "data:", "javascript:")):
                continue
            path_part = unquote(parts.path)
            if path_part == "":
                target = f
            else:
                target = (f.parent / path_part) if not path_part.startswith("/") else (SITE / path_part.lstrip("/"))
                target = target.resolve()
                if target.is_dir():
                    target = target / "index.html"
                if not target.exists():
                    if target.suffix == ".pdf" and not pdfs_built:
                        continue            # PDFs were skipped on this local build (no browser)
                    problems.append(f"{rel}: broken link ({tag}) -> {url}")
                    continue
            if parts.fragment and target.suffix == ".html":
                tp = pages.get(target) or pages.get(Path(str(target)))
                if tp is None and target.exists():
                    tp = parse(target)
                if tp is not None and unquote(parts.fragment) not in tp.ids:
                    problems.append(f"{rel}: broken anchor -> {url}")

    # Normalize page keys for resolved lookups
    if problems:
        print(f"check_site: {len(problems)} problem(s) found")
        for pr in problems:
            print("  -", pr)
        return 1
    print(f"check_site: OK ({len(files)} pages checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
