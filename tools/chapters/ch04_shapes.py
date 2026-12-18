"""Figure for chapters/04-center-spread.qmd: images/04-shapes.svg (four shapes).

Run by hand: python tools/chapters/ch04_shapes.py
Made-up teaching data only (counts of friends per number of shows). No survey row is used.
Mean and median are computed from the counts below, so the drawing cannot disagree with the
numbers in the figure's alt text. Standard library only. (The file name does not match
ch[0-9][0-9].py, so compute.py does not load it as a variables module.)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "images" / "04-shapes.svg"

# counts of friends who went to 0, 1, 2, ... 10 shows (made up)
PANELS = [
    ("Symmetric", "#1f6f8b", [1, 3, 6, 10, 14, 16, 14, 10, 6, 3, 1]),
    ("Skewed right", "#1f6f8b", [16, 15, 12, 9, 6, 4, 3, 2, 1, 1, 1]),
    ("Skewed left", "#1f6f8b", [1, 1, 1, 2, 3, 4, 6, 9, 12, 15, 16]),
    ("Two peaks", "#1f6f8b", [8, 13, 9, 3, 1, 1, 2, 4, 10, 14, 7]),
]
INK = "#1f2933"
MEAN = "#8a1c4f"
MED = "#1b6e3a"
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif\""


def stats(counts):
    vals = [v for v, c in enumerate(counts) for _ in range(c)]
    n = len(vals)
    mean = sum(vals) / n
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    return mean, med, n


def text(x, y, s, size=14, anchor="middle", weight=400, fill=INK):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}">{s}</text>')


def panel(ox, oy, title, color, counts):
    w, h = 330, 150          # plot area
    top = max(counts)
    bw = w / len(counts)
    out = [text(ox + w / 2, oy - 14, title, 16, weight=700)]
    for i, c in enumerate(counts):
        bh = h * c / (top * 1.1)
        out.append(f'<rect x="{ox + i * bw + 1:.1f}" y="{oy + h - bh:.1f}" width="{bw - 2:.1f}" '
                   f'height="{bh:.1f}" fill="{color}" fill-opacity="0.75"/>')
    out.append(f'<line x1="{ox}" y1="{oy + h}" x2="{ox + w}" y2="{oy + h}" stroke="{INK}" stroke-width="2"/>')
    for v in (0, 5, 10):
        x = ox + (v + 0.5) * bw
        out.append(text(x, oy + h + 17, str(v), 13))
    out.append(text(ox + w / 2, oy + h + 36, "Live shows attended", 13))
    mean, med, _ = stats(counts)
    xm = ox + (mean + 0.5) * bw
    xd = ox + (med + 0.5) * bw
    out.append(f'<line x1="{xm:.1f}" y1="{oy - 4}" x2="{xm:.1f}" y2="{oy + h}" stroke="{MEAN}" stroke-width="3"/>')
    out.append(f'<line x1="{xd:.1f}" y1="{oy - 4}" x2="{xd:.1f}" y2="{oy + h}" stroke="{MED}" '
               f'stroke-width="3" stroke-dasharray="7 5"/>')
    return out


def build():
    W, H = 760, 520
    body = []
    pos = [(30, 50), (400, 50), (30, 290), (400, 290)]
    for (ox, oy), (t, c, counts) in zip(pos, PANELS):
        body += panel(ox, oy, t, c, counts)
    # legend
    ly = 505
    body.append(f'<line x1="250" y1="{ly - 5}" x2="290" y2="{ly - 5}" stroke="{MEAN}" stroke-width="3"/>')
    body.append(text(298, ly, "Mean", 14, "start"))
    body.append(f'<line x1="380" y1="{ly - 5}" x2="420" y2="{ly - 5}" stroke="{MED}" stroke-width="3" stroke-dasharray="7 5"/>')
    body.append(text(428, ly, "Median", 14, "start"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" {FONT}>\n<title>Four shapes of a distribution: symmetric, skewed right, '
            f'skewed left, two peaks</title>\n<rect width="{W}" height="{H}" fill="#ffffff"/>\n'
            + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    for t, _, counts in PANELS:
        m, d, n = stats(counts)
        print(f"{t}: n={n} mean={m:.2f} median={d}")
    svg = build()
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != svg:
        OUT.write_text(svg, encoding="utf-8", newline="\n")
        print("wrote", OUT)
