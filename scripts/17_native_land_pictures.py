"""Pictures for the two Native land posts, in the new site design. Written to images/v2/ of each post in research-projects.

  map      child poverty by school district, 2024, with the districts on Native land outlined
  covers   the same map (accountability-is-patriotism-native-land) and the two groups side by side (child-poverty-native-land)

Same map data and steps as the children-poverty-viz cover (15_cover_v2.py). Nothing is downloaded.

    .venv/bin/python scripts/17_native_land_pictures.py
"""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


c15, c16 = module("c15", "15_cover_v2.py"), module("c16", "16_native_land.py")
from matplotlib.collections import PolyCollection  # noqa: E402
plt, d4, old, px = c15.plt, c15.d4, c15.old, c15.px
POSTS = c15.ROOT.parent / "research-projects" / "posts"
OUTLINE = d4.SERIES[1]                                   # light orange, on blue
AREAS = {                                                # the places the first map named
    "Navajo Nation, Hopi, Zuni": ("Navajo Nation Reservation", "Hopi Reservation", "Zuni Reservation"),
    "Fort Apache, San Carlos": ("Fort Apache Reservation", "San Carlos Reservation"),
    "Pine Ridge, Rosebud, Cheyenne River, Standing Rock": ("Pine Ridge Reservation", "Rosebud Indian Reservation", "Cheyenne River Reservation", "Standing Rock Reservation"),
}


def shapes():
    md = json.loads((old.PROC / "map_data.json").read_text())
    i = md["years"].index(2024)
    native = {r["geoid"]: r["main_native_land_area"] for r in csv.DictReader(open(old.PROC / "native_land_districts.csv"))}
    polys, cols, lines, where = [], [], [], {k: [] for k in AREAS}
    for d in md["d"]:
        rr = list(old.rings(md["geo"][d["id"]], outer_only=True)) if d["id"] in md["geo"] else []
        if d["id"] in native:
            lines += rr
            for k, names in AREAS.items():
                if native[d["id"]] in names:
                    where[k] += rr
        if d["l"] == "s":
            continue
        k, p = d["k"][i], d["p"][i]
        b = 7 if k < old.FLOOR else int(np.searchsorted(old.BINS, 100 * p / k, side="right"))
        polys += rr
        cols += [(c15.RAMP + [c15.SMALL])[b]] * len(rr)
    print("Native land districts on the map:", sum(g in md["geo"] for g in native))
    return polys, cols, [r for b in md["borders"] for r in old.rings(b)], lines, {k: np.vstack(v) for k, v in where.items()}


def legend(fig, W, H, x, y, w, h, size, small=True):
    for i, c in enumerate(c15.RAMP):
        fig.add_artist(plt.Rectangle(((x + i * w / 7) / W, 1 - (y + h) / H), w / 7 / W, h / H, color=c, lw=0, transform=fig.transFigure))
    for i, b in enumerate(old.BINS):
        fig.text((x + (i + 1) * w / 7) / W, 1 - (y + h + 8) / H, f"{b}%", fontsize=px(size), color=d4.TEXT_MUTED, ha="center", va="top")
    fig.text(x / W, 1 - (y - 10) / H, "Share of children in poverty", fontsize=px(size), color=d4.TEXT_MUTED, va="bottom")


def key(fig, W, H, x, y, s, text, size, **k):
    fig.add_artist(plt.Rectangle((x / W, 1 - (y + s) / H), s * 1.4 / W, s / H, transform=fig.transFigure, **k))
    fig.text((x + s * 1.4 + 12) / W, 1 - (y + s / 2) / H, text, fontsize=px(size), color=d4.TEXT_MUTED, va="center", linespacing=1.15)


def the_map(s):
    polys, cols, borders, lines, where = s
    W, H = 1600, 1220
    fig = plt.figure(figsize=(W / d4.DPI, H / d4.DPI), dpi=d4.DPI)
    ax = fig.add_axes([20 / W, 1 - 1060 / H, 1560 / W, 960 / H]); ax.grid(False)
    c15.draw_map(ax, polys, cols, borders, None, .1)
    ax.add_collection(PolyCollection(lines, facecolors="none", edgecolors=OUTLINE, linewidths=1.0, zorder=5))
    spot = {"Navajo Nation, Hopi, Zuni": ((.02, .30), "left", "Navajo Nation,\nHopi, Zuni", "lo"), "Fort Apache, San Carlos": ((.235, .13), "left", "Fort Apache,\nSan Carlos", "bottom"),
            "Pine Ridge, Rosebud, Cheyenne River, Standing Rock": ((.40, 1.045), "center", "Pine Ridge, Rosebud,\nCheyenne River, Standing Rock", "top")}
    for name, (xy, ha, text, side) in spot.items():
        v = where[name]; (x0, y0), (x1, y1) = v.min(0), v.max(0)
        to = {"lo": (x0, (y0 + y1) / 2), "bottom": ((x0 + x1) / 2, y1), "top": ((x0 + x1) / 2, y0)}[side]
        ax.annotate(text, to, xytext=xy, textcoords="axes fraction", ha=ha, va="center", fontsize=px(32), fontweight="semibold", color=d4.TEXT, linespacing=1.2, zorder=9,
                    annotation_clip=False, bbox=dict(fc=d4.BG, ec="none", alpha=.92, pad=2), arrowprops=dict(arrowstyle="-", color=d4.TEXT, lw=1.3, shrinkA=2, shrinkB=0))
    legend(fig, W, H, 60, 1140, 620, 28, 28)
    key(fig, W, H, 780, 1138, 30, "Districts on Native land", 28, fc="none", ec=OUTLINE, lw=2)
    key(fig, W, H, 1200, 1138, 30, "Fewer than 100 children", 28, color=c15.SMALL, lw=0)
    out = POSTS / "accountability-is-patriotism-native-land/images/v2/native-land-map.png"
    d4.save(fig, out); plt.close(fig); print("wrote", out)


def map_cover(s):
    polys, cols, borders, lines, _ = s
    W, H = c15.W, c15.H
    fig, axes = c15.cover_figure("ACCOUNTABILITY IS PATRIOTISM", ["Child poverty", "on Native land"], ["Share of children ages 5 to 17,", "by school district, 2024"])
    ax = axes(700, 130, 860, 690)
    c15.draw_map(ax, polys, cols, borders, None, .15)
    ax.add_collection(PolyCollection(lines, facecolors="none", edgecolors=OUTLINE, linewidths=.8, zorder=5))
    legend(fig, W, H, 700, 880, 540, 26, 26)
    key(fig, W, H, 1290, 878, 30, "Districts on\nNative land", 28, fc="none", ec=OUTLINE, lw=2)
    out = POSTS / "accountability-is-patriotism-native-land/images/v2/accountability-is-patriotism-native-land-hero-1680x1080.png"
    d4.save(fig, out); plt.close(fig); print("wrote", out)


def swarm_cover(share=False):
    """The cover, or with share=True the wider 1200x630 picture that link previews use."""
    H = c15.H
    c15.H = 882 if share else H
    a, b = c16.load(); n, r = c16.stats(a), c16.stats(b)
    fig, axes = c15.cover_figure("INTERACTIVE CHART", ["Child poverty", "on Native land"], ["Median rate by school", "district, 2024"])
    x, y, w, h = (780, 160, 770, 640) if share else (780, 230, 770, 720)
    ax = axes(x, y, w, h); ax.set_xlim(0, w); ax.set_ylim(0, 62); ax.set_xticks([]); ax.grid(True, axis="y"); ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"]); ax.tick_params(labelsize=px(26), pad=5)
    cx, half, rad, k = (190, 560), 165, 7.2, h / 62
    placed = []
    for d in sorted(a, key=lambda d: d["rate"]):
        cy = d["rate"] * k
        for j in range(400):
            c = (1 if j % 2 else -1) * ((j + 1) // 2) * rad * .7
            if all(np.hypot(c - q[0], cy - q[1]) >= rad * 2.08 for q in placed):
                break
        placed.append((c, cy))
    count = np.bincount([int(d["rate"] + .5) for d in b]); keep = [i for i, v in enumerate(count) if v > c16.FEW]
    wide = np.array([count[i] for i in keep]) / count.max() * half
    ax.fill_betweenx(keep, cx[1] - wide, cx[1] + wide, color="#8a939d", alpha=.38, lw=0, zorder=3)
    size = (rad * 2 * 72 / d4.DPI) ** 2
    ax.scatter([cx[0] + q[0] for q in placed], [q[1] / k for q in placed], s=size, color=d4.ACCENT, alpha=.62, lw=0, zorder=4)
    for c, s, reach in ((cx[0], n, max(q[0] for q in placed) + rad), (cx[1], r, half)):
        ax.add_patch(plt.Rectangle((c - 44, s["q1"]), 88, s["q3"] - s["q1"], fc="none", ec=d4.TEXT, lw=1.3, zorder=6)); ax.plot([c - 44, c + 44], [s["median"]] * 2, color=d4.TEXT, lw=3, solid_capstyle="butt", zorder=7)
    ax.text(cx[0] + 92, n["median"], f"{n['median']:.1f}%", fontsize=px(36), fontweight="bold", color=d4.ACCENT, va="center", zorder=8)
    ax.text(cx[1] + 54, r["median"], f"{r['median']:.1f}%", fontsize=px(34), fontweight="bold", color=d4.TEXT, va="center", zorder=8)
    for c, t, col in ((cx[0], "On Native land", d4.ACCENT), (cx[1], "Everywhere else", d4.TEXT)):
        fig.text((x + c) / c15.W, 1 - (y - 60) / c15.H, t, fontsize=px(32), fontweight="semibold", color=col, ha="center", va="top")
    out = POSTS / f"child-poverty-native-land/images/v2/child-poverty-native-land-{'share-1200x630' if share else 'hero-1680x1080'}.png"
    d4.save(fig, out); plt.close(fig); c15.H = H
    if share:
        from PIL import Image
        Image.open(out).convert("RGB").resize((1200, 630), Image.LANCZOS).save(out)
    print("wrote", out)


if __name__ == "__main__":
    s = shapes()
    the_map(s); map_cover(s); swarm_cover(); swarm_cover(share=True)
