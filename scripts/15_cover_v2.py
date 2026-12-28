"""Cover for children-poverty-viz in the new site design: words on the left, the 2024 map on the right, on white.

Same data, bins and small-district rule as the first cover (12_hero.py), from data/processed/map_data.json. The color
scale is one hue, light to dark, through D4TP blue. Nothing is downloaded or recomputed.

    .venv/bin/python scripts/15_cover_v2.py
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "children-poverty-viz"
OUT = ROOT / "posts" / SLUG / "images" / "v2" / f"{SLUG}-hero-1680x1080.png"

sys.path.insert(0, str(Path(__file__).resolve().parent))
spec = importlib.util.spec_from_file_location("first_cover", Path(__file__).resolve().parent / "12_hero.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)          # for rings(), area(), the bins and the data path; its main() is not run
matplotlib.rcdefaults()
matplotlib.use("Agg")
RAMP = ["#dbe8f5", "#b7d1ea", "#8cb6dd", "#5b96cc", "#2b76bb", "#0b5396", "#052c52"]     # light to dark, through D4TP blue
SMALL = "#c9cdd2"                                                                       # the theme's context gray, lightened
BLUE = d4.ACCENT
d4.use()
plt.rcParams["text.parse_math"] = False
W, H = 1680, 1080


def px(size):
    """Font size in points for a size in pixels."""
    return size * 72 / d4.DPI


def cover_figure(kicker, headline, subline):
    """The Step 2d cover: words in the left column. Returns the figure and a helper that places axes by pixels from the top left."""
    fig = plt.figure(figsize=(W / d4.DPI, H / d4.DPI), dpi=d4.DPI)
    y = (H - (40 + 62 + 76 * len(headline) + 26 + 48 * len(subline))) // 2 - 20
    fig.add_artist(plt.Rectangle((140 / W, 1 - (y + 8) / H), 64 / W, 8 / H, color=BLUE, transform=fig.transFigure))

    def t(y, s, size, font, c, w):
        fig.text(140 / W, 1 - y / H, s, fontsize=px(size), family=font, color=c, fontweight=w, va="top")
    t(y + 40, kicker, 30, "Inter", BLUE, "semibold")
    y += 102
    for s in headline:
        t(y, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
        y += 76
    y += 26
    for s in subline:
        t(y, s, 36, "Inter", d4.TEXT_MUTED, "normal")
        y += 48
    t(H - 138, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")

    def axes(x, y, w, h):
        ax = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])
        ax.grid(False)
        return ax
    return fig, axes


def draw_map(ax, polys, cols, borders, edge, lw):
    order = np.argsort([-old.area(r) for r in polys])          # largest first, so enclaves sit on top
    polys, cols = [polys[k] for k in order], [cols[k] for k in order]
    ax.add_collection(PolyCollection(polys, facecolors=cols, edgecolors=edge or cols, linewidths=lw))
    ax.add_collection(PolyCollection(borders, facecolors="none", edgecolors=d4.TEXT_MUTED,
                                     linewidths=[0.5 if old.area(r) > 1e6 else 0.12 for r in borders]))   # thin on small islands
    ax.set_aspect("equal")
    ax.axis("off")
    big = np.vstack([r for r in polys if old.area(r) > 3000])     # frame on the land a reader can see
    (x0, y0), (x1, y1) = big.min(0), big.max(0)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)                                        # grid y points down


def main():
    md = json.loads((old.PROC / "map_data.json").read_text())
    i = md["years"].index(2024)
    rate = 100 * sum(d["p"][i] for d in md["d"]) / sum(d["k"][i] for d in md["d"])
    assert round(rate, 1) == 14.4, rate                        # the figure printed on the first cover
    polys, cols, count = [], [], [0] * 8
    for d in md["d"]:
        if d["l"] == "s":                                      # secondary districts overlap elementary ones; the viz does not fill them
            continue
        k, p = d["k"][i], d["p"][i]
        b = 7 if k < old.FLOOR else int(np.searchsorted(old.BINS, 100 * p / k, side="right"))
        count[b] += 1
        for r in old.rings(md["geo"][d["id"]], outer_only=True):
            polys.append(r)
            cols.append((RAMP + [SMALL])[b])
    print(f"2024 rate {rate:.1f}%; districts per step, then small districts: {count}")
    borders = [r for b in md["borders"] for r in old.rings(b)]

    fig, axes = cover_figure("INTERACTIVE MAP", ["Child poverty", "by school", "district"], ["Share of children", "ages 5 to 17, 2024"])
    draw_map(axes(690, 130, 860, 690), polys, cols, borders, None, 0.15)

    lx, ly, lw, lh = 760, 880, 490, 26
    for i, c in enumerate(RAMP):
        fig.add_artist(plt.Rectangle(((lx + i * lw / 7) / W, 1 - (ly + lh) / H), lw / 7 / W, lh / H, color=c, lw=0, transform=fig.transFigure))
    for i, b in enumerate(old.BINS):
        fig.text((lx + (i + 1) * lw / 7) / W, 1 - (ly + lh + 10) / H, f"{b}%", fontsize=px(26), color=d4.TEXT_MUTED, ha="center", va="top")
    fig.text(lx / W, 1 - (ly - 12) / H, "Share of children in poverty", fontsize=px(28), color=d4.TEXT_MUTED, va="bottom")
    fig.add_artist(plt.Rectangle((1300 / W, 1 - (ly + lh) / H), 36 / W, lh / H, color=SMALL, lw=0, transform=fig.transFigure))
    fig.text(1348 / W, 1 - (ly + lh / 2) / H, "Fewer than\n100 children", fontsize=px(28), color=d4.TEXT_MUTED, va="center", linespacing=1.15)
    d4.save(fig, OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
