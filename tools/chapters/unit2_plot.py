"""Shared helpers for the Unit 2 chapters (ch07 to ch12): small SVG drawing tools and normal-curve
arithmetic. Not a chapter module (compute.py only loads chNN.py). Standard library only."""
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent.parent
IMAGES = ROOT / "images"
MINUS = "\u2212"
INK, MUTED, GRID = "#1f2933", "#4a5560", "#d5dbe1"
BLUE, ORANGE, PLUM, GREEN = "#1f6f8b", "#b45309", "#8a1c4f", "#1b6e3a"
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif\""
N01 = NormalDist()


def mean(v):
    return sum(v) / len(v)


def sd(v, pop=False):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - (0 if pop else 1)))


def col(rows, name, where=None):
    return [float(r[name]) for r in rows if r[name].strip() and (where is None or where(r))]


def f(x, d=2):
    """Fixed decimals with a real minus sign, never -0.00."""
    s = f"{x:.{d}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace("-", MINUS)


def pct(x, d=1):
    return f(100 * x, d)


def pval(p, d=3):
    return "less than 0.001" if p < 0.001 else f(p, d)


def letter(columns, name):
    i, s = columns.index(name) + 1, ""
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def text(x, y, s, size=14, anchor="middle", weight=400, fill=INK, rotate=None):
    rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}"{rot}>{s}</text>')


def line(x1, y1, x2, y2, stroke=INK, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
            f'stroke-width="{w}"{d}/>')


def rect(x, y, w, h, fill, opacity=1.0, stroke="none"):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{max(h, 0):.1f}" fill="{fill}" '
            f'fill-opacity="{opacity}" stroke="{stroke}"/>')


def doc(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" {FONT}>\n<title>{title}</title>\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n'
            + "\n".join(body) + "\n</svg>\n")


def save(name, svg):
    IMAGES.mkdir(exist_ok=True)
    p = IMAGES / name
    if not p.exists() or p.read_text(encoding="utf-8") != svg:
        p.write_text(svg, encoding="utf-8", newline="\n")


class Panel:
    """A plot box: x range on the page, data range on x, and a top value on y."""

    def __init__(self, x0, x1, ytop, ybase, lo, hi, ymax):
        self.x0, self.x1, self.yt, self.yb = x0, x1, ytop, ybase
        self.lo, self.hi, self.ymax = lo, hi, ymax
        self.out = []

    def sx(self, v):
        return self.x0 + (self.x1 - self.x0) * (v - self.lo) / (self.hi - self.lo)

    def sy(self, v):
        return self.yb - (self.yb - self.yt) * v / self.ymax

    def axis(self, ticks, label=None, fmt=str, size=13):
        self.out.append(line(self.x0, self.yb, self.x1, self.yb))
        for t in ticks:
            self.out.append(line(self.sx(t), self.yb, self.sx(t), self.yb + 5, INK, 1.5))
            self.out.append(text(self.sx(t), self.yb + 19, fmt(t), size))
        if label:
            self.out.append(text((self.x0 + self.x1) / 2, self.yb + 39, label, size))

    def curve(self, dist, stroke=BLUE, w=3, scale=1.0, dash=None):
        pts = []
        for i in range(241):
            v = self.lo + (self.hi - self.lo) * i / 240
            pts.append(f"{self.sx(v):.1f},{self.sy(dist.pdf(v) * scale):.1f}")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{stroke}" stroke-width="{w}"{d}/>')

    def shade(self, dist, a, b, fill=ORANGE, opacity=0.55, scale=1.0):
        a, b = max(a, self.lo), min(b, self.hi)
        pts = [f"{self.sx(a):.1f},{self.yb:.1f}"]
        for i in range(81):
            v = a + (b - a) * i / 80
            pts.append(f"{self.sx(v):.1f},{self.sy(dist.pdf(v) * scale):.1f}")
        pts.append(f"{self.sx(b):.1f},{self.yb:.1f}")
        self.out.append(f'<polygon points="{" ".join(pts)}" fill="{fill}" fill-opacity="{opacity}"/>')

    def bars(self, edges, heights, fill=BLUE, opacity=0.75, hot=None, hotfill=ORANGE):
        for i, h in enumerate(heights):
            a, b = self.sx(edges[i]), self.sx(edges[i + 1])
            c = hotfill if hot and hot(edges[i], edges[i + 1]) else fill
            self.out.append(rect(a + 0.5, self.sy(h), max(b - a - 1, 0.6), self.yb - self.sy(h), c, opacity))


def bins(values, lo, width, k):
    """Counts in k bins [lo + i*width, lo + (i+1)*width); the last bin includes its right edge."""
    edges = [lo + i * width for i in range(k + 1)]
    counts = [0] * k
    for v in values:
        i = int(math.floor((v - lo) / width + 1e-9))
        if i == k and abs(v - edges[-1]) < 1e-9:
            i = k - 1
        assert 0 <= i < k, v
        counts[i] += 1
    return edges, counts
