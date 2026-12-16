"""Scan the rendered site (_site) for common problems. Exit 1 if any are found.

Checks: images without alt, pages without lang, broken internal links (files
and #anchors), unresolved {{< var shortcodes, and "TODO" / "coming soon"
outside stub chapters (pages containing a .stub-note element).
Standard library only. Usage: python tools/check_site.py [site_dir]
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.links = []      # (tag, url)
        self.ids = set()
        self.imgs_no_alt = []
        self.text = []
        self.stub = False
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


def main():
    if not SITE.is_dir():
        print(f"ERROR: {SITE} not found. Run quarto render first.")
        return 1
    files = sorted(SITE.rglob("*.html"))
    pages = {f: parse(f) for f in files}
    problems = []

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
