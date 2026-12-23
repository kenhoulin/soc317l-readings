"""Shared drawing helpers for the Unit 3 chapters (ch13 to ch19), on top of unit2_plot.py. Not a chapter module."""
from unit2_plot import *  # noqa: F401,F403
from unit2_plot import BLUE, GREEN, GRID, INK, MUTED, ORANGE, PLUM, f, line, mean, pval, text
from unit3_stats import *  # noqa: F401,F403


def circle(x, y, r, fill, opacity=1.0, stroke="none", sw=1.5):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{sw}"/>'


def diamond(x, y, r, fill, opacity=1.0, stroke="none"):
    return (f'<path d="M{x:.1f} {y - r:.1f}L{x + r:.1f} {y:.1f}L{x:.1f} {y + r:.1f}L{x - r:.1f} {y:.1f}Z" fill="{fill}" '
            f'fill-opacity="{opacity}" stroke="{stroke}"/>')


def triangle(x, y, r, fill, opacity=1.0):
    return f'<path d="M{x:.1f} {y - r:.1f}L{x + r:.1f} {y + r * .8:.1f}L{x - r:.1f} {y + r * .8:.1f}Z" fill="{fill}" fill-opacity="{opacity}"/>'


def halo(x, y, s, size=14, anchor="middle", weight=700, fill=INK):
    """Text with a white outline, for labels that sit on top of marks."""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" '
            f'stroke="#ffffff" stroke-width="4" paint-order="stroke" stroke-linejoin="round">{s}</text>')


class Plot:
    """A plot with two numeric axes."""

    def __init__(self, x0, x1, ytop, ybase, xlo, xhi, ylo, yhi):
        self.x0, self.x1, self.yt, self.yb = x0, x1, ytop, ybase
        self.xlo, self.xhi, self.ylo, self.yhi = xlo, xhi, ylo, yhi
        self.out = []

    def sx(self, v):
        return self.x0 + (self.x1 - self.x0) * (v - self.xlo) / (self.xhi - self.xlo)

    def sy(self, v):
        return self.yb - (self.yb - self.yt) * (v - self.ylo) / (self.yhi - self.ylo)

    def axes(self, xt, yt, xlab=None, ylab=None, xf=str, yf=str, size=13, grid=True):
        for t in yt:
            if grid:
                self.out.append(line(self.x0, self.sy(t), self.x1, self.sy(t), GRID, 1))
            self.out.append(text(self.x0 - 8, self.sy(t) + 4.5, yf(t), size, "end"))
        self.out.append(line(self.x0, self.yb, self.x1, self.yb))
        self.out.append(line(self.x0, self.yt, self.x0, self.yb))
        for t in xt:
            self.out.append(line(self.sx(t), self.yb, self.sx(t), self.yb + 5, INK, 1.5))
            self.out.append(text(self.sx(t), self.yb + 19, xf(t), size))
        if xlab:
            self.out.append(text((self.x0 + self.x1) / 2, self.yb + 40, xlab, size + 1))
        if ylab:
            self.out.append(text(self.x0 - 44, (self.yt + self.yb) / 2, ylab, size + 1, rotate=-90))

    def dot(self, x, y, r=4.5, fill=BLUE, opacity=0.65, shape=circle):
        self.out.append(shape(self.sx(x), self.sy(y), r, fill, opacity))

    def seg(self, x1, y1, x2, y2, stroke=INK, w=2.5, dash=None):
        self.out.append(line(self.sx(x1), self.sy(y1), self.sx(x2), self.sy(y2), stroke, w, dash))


def fan(values, width, gap):
    """Sideways offsets that keep equal or close values from sitting on top of each other."""
    placed, off = [], [0.0] * len(values)
    for i in sorted(range(len(values)), key=lambda k: values[k]):
        for step in range(400):
            o = ((step + 1) // 2) * gap * (1 if step % 2 else -1)
            if all(abs(values[i] - v) * width >= gap or abs(o - p) >= gap for v, p in placed):
                break
        placed.append((values[i], o))
        off[i] = o
    return off


def curve(p, fn, stroke=BLUE, w=3, dash=None, k=300):
    """Draw y = fn(x) on a Panel."""
    pts = " ".join(f"{p.sx(v):.1f},{p.sy(fn(v)):.1f}" for v in (p.lo + (p.hi - p.lo) * i / k for i in range(k + 1)))
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p.out.append(f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{w}"{d}/>')


def shade(p, fn, a, b, fill=ORANGE, opacity=0.6, k=120):
    pts = [f"{p.sx(a):.1f},{p.yb:.1f}"] + [f"{p.sx(v):.1f},{p.sy(fn(v)):.1f}" for v in (a + (b - a) * i / k for i in range(k + 1))] + [f"{p.sx(b):.1f},{p.yb:.1f}"]
    p.out.append(f'<polygon points="{" ".join(pts)}" fill="{fill}" fill-opacity="{opacity}"/>')


def pack_t(r, d=2):
    """A two-sample t test as strings, for {{< var >}}."""
    o = {k: f(r[k], d) for k in ("m1", "m2", "s1", "s2", "gap")}
    o.update({"n1": str(r["n1"]), "n2": str(r["n2"]), "n": str(r["n1"] + r["n2"]), "gapabs": f(abs(r["gap"]), d), "se": f(r["se"], 3), "se2": f(r["se"]), "t": f(r["t"]), "abst": f(abs(r["t"])),
              "df": f"{r['df']:,}", "p": pval(r["p"]), "p5": f(r["p"], 5), "pw": pval(r["pw"]), "sp": f(r["sp"]), "d": f(r["d"]), "absd": f(abs(r["d"]))})
    return o


def pack_1(r, d=2):
    """A one-sample or paired t test as strings."""
    return {"n": f"{r['n']:,}", "m": f(r["m"], d), "mabs": f(abs(r["m"]), d), "s": f(r["s"], d), "se": f(r["se"], 3), "t": f(r["t"]), "abst": f(abs(r["t"])),
            "df": f"{r['df']:,}", "p": pval(r["p"]), "p5": f(r["p"], 5), "d": f(r["d"]), "absd": f(abs(r["d"]))}
