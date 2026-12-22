"""Scan the rendered site (_site) for common problems. Exit 1 if any are found.

Checks: images without alt, pages without lang, broken internal links (files
and #anchors), unresolved {{< var shortcodes, and "TODO" / "coming soon"
outside stub chapters (pages containing a .stub-note element), and data files:
the site must not contain any .csv/.tsv/.xls/.xlsx file except those listed in
ALLOWED_DATA_FILES (privacy: no row-level data from any dataset on the public site).
PDFs: every page in chapters/ and exercises/ must carry its "Download PDF" link
(a.pdf-download) and the light/dark switch and the hide/show menu button, and when PDFs were built (any .pdf under chapters/ or exercises/, or the
CI environment variable is set) every such page must have a PDF of at least 10 KB and one page.
Standard library only. Usage: python tools/check_site.py [site_dir]
"""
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

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


def parse(path):
    p = Page()
    raw = path.read_text(encoding="utf-8")
    p.feed(raw)
    p.raw = raw
    return p


def pdf_pages(path):
    return len(re.findall(rb"/Type\s*/Page[^s]", path.read_bytes()))


def main():
    if not SITE.is_dir():
        print(f"ERROR: {SITE} not found. Run quarto render first.")
        return 1
    files = sorted(SITE.rglob("*.html"))
    pages = {f: parse(f) for f in files}
    problems = []

    for f in sorted(SITE.rglob("*")):
        if f.is_file() and f.suffix.lower() in DATA_SUFFIXES:
            rel = f.relative_to(SITE).as_posix()
            if rel not in ALLOWED_DATA_FILES:
                problems.append(f"{rel}: data file in the built site (not in ALLOWED_DATA_FILES)")

    pdf_sections = ("chapters", "exercises")
    pdfs_built = bool(os.environ.get("CI")) or any(
        SITE.joinpath(sec).glob("*.pdf") for sec in pdf_sections if SITE.joinpath(sec).is_dir())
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

        text = " ".join(p.text)
        if re.search(r"\{\{(<|&lt;|%)", p.raw):
            problems.append(f"{rel}: unresolved shortcode ({{{{< ... >}}}}) in text")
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
