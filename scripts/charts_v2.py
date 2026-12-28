"""Charts and cover for six-takeaways-child-poverty, redrawn in the new site design
(~/.claude/d4tp-process/CHARTS.md, "Rebuilding an older chart"). Only the look changes.

Numbers come from the saved files the first versions wrote or read
(scripts/14_takeaways.py): data/processed/takeaway1_county_gaps.csv, takeaways_*.csv
and p60_287_children_income_to_poverty.csv. Nothing is downloaded or recomputed.

Each chart writes a PNG, a CSV (date, value, series) and a .meta.json to
posts/six-takeaways-child-poverty/images/v2/.

    .venv/bin/python scripts/charts_v2.py
"""
import csv
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
SLUG = "six-takeaways-child-poverty"
OUT = ROOT / "posts" / SLUG / "images" / "v2"
BLUE, GRAY = d4.ACCENT, d4.CONTEXT
ORANGE, ORANGE_TEXT = d4.SERIES[1], d4.SERIES_TEXT[1]
BOLD = {"fontweight": "semibold"}
SAIPE = "U.S. Census Bureau, SAIPE school district estimates"
METHOD = "https://github.com/Data4ThePeople/ChildPovertyDistrict/blob/main/DATASETS.md"
d4.use()
plt.rcParams["text.parse_math"] = False


def out(fig, stem, rows, *, source=SAIPE, through="2024-12-31", **meta):
    d4.save(fig, OUT / f"{stem}.png")
    plt.close(fig)
    with open(OUT / f"{stem}.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "value", "series"])
        w.writerows(rows)
    d4.write_meta(OUT / stem, source=source, data_through=through, method_link=METHOD, **meta)


def canvas(height, width=1600):
    """A figure plus a helper that places axes by pixels from the top left."""
    fig = plt.figure(figsize=(width / d4.DPI, height / d4.DPI), dpi=d4.DPI)

    def axes(x, y, w, h):
        ax = fig.add_axes([x / width, 1 - (y + h) / height, w / width, h / height])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        return ax
    return fig, axes


def words(fig, items, y, x=40, gap=55, size=d4.TICK_PT):
    """Legend as colored words, y in pixels from the top."""
    W, H = fig.bbox.width, fig.bbox.height
    for name, color in items:
        t = fig.text(x / W, 1 - y / H, name, fontsize=size, color=color, va="center", **BOLD)
        x += t.get_window_extent(fig.canvas.get_renderer()).width + gap


def signed(v):
    return f"{v:+.1f}".replace("-", "\u2212")


HIGH_LOW = [("Highest-poverty district", ORANGE_TEXT), ("Lowest-poverty district", BLUE)]


def dumbbell(ax, y, r, ms):
    ax.plot([r.lo_rate, r.hi_rate], [y, y], color=d4.GRID, lw=5, zorder=2, solid_capstyle="butt")
    ax.plot([r.hi_rate], [y], "o", color=ORANGE, ms=ms, zorder=3, clip_on=False)
    ax.plot([r.lo_rate], [y], "o", color=BLUE, ms=ms, zorder=3, clip_on=False)


# 1. Same county, worlds apart
def same_county():
    allg = pd.read_csv(PROC / "takeaway1_county_gaps.csv")
    here = allg.index[allg.county == "Montgomery County, OH"]
    assert len(here) == 1
    rank = int(here[0]) + 1
    H, plot = 1800, 1590
    fig, axes = canvas(H)
    words(fig, HIGH_LOW, 60)
    ax = axes(50, 110, 640, plot)
    ax.set_ylim(plot, 0)
    ax.set_xlim(0, 60)
    ax.set_yticks([])
    ax.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax.grid(True, axis="x")
    white = dict(facecolor=d4.BG, edgecolor="none", pad=1.5)
    rows, y = [], 0
    for r in [*allg.head(10).itertuples(), *allg.loc[here].itertuples()]:
        if r.county == "Montgomery County, OH":
            ax.plot([0, 60 * 1510 / 640], [y + 12] * 2, color=d4.TEXT_MUTED, lw=1, ls=(0, (3, 3)), clip_on=False)
            ax.text(0, y + 50, f"Also: Montgomery County, OH (Dayton), the {rank}th-widest gap", fontsize=d4.NOTE_PT,
                    color=d4.TEXT_MUTED, va="center", bbox=white)
            y += 85
        ax.text(0, y + 32, r.county, fontsize=d4.NOTE_PT, va="center", bbox=white, zorder=1, **BOLD)
        dumbbell(ax, y + 88, r, 10)
        for k, (rate, name, color) in enumerate([(r.hi_rate, r.high, ORANGE_TEXT), (r.lo_rate, r.low, BLUE)]):
            ax.text(60 * 710 / 640, y + 36 + 48 * k, f"{rate:.1f}%  {name}", fontsize=13.5, color=color, va="center",
                    clip_on=False)
            rows.append(("2024", rate, f"{r.county}: {('highest', 'lowest')[k]}, {name}"))
        y += 136
    out(fig, "01-same-county-worlds-apart", rows, width="wide", title="Same county, worlds apart",
        caption="Child poverty rate, ages 5 to 17, 2024, in the highest- and lowest-poverty school district in each county. "
                "Districts with 1,000 or more children and 90% or more of them in the county. The 10 widest gaps, plus "
                "Montgomery County, OH.",
        alt="Dot chart of the highest-poverty school district, in orange, and the lowest, in blue, in the 10 counties with "
            "the widest gap, 2024. Wayne County, MI: Hamtramck 52.3% and Grosse Ile 3.9%. Muskegon County, MI: Muskegon "
            "Heights 57.0% and Mona Shores 11.1%. Mahoning County, OH: Youngstown 50.0% and Canfield 5.4%. Below a dashed "
            "line, Montgomery County, OH, home to Dayton and the 12th-widest gap: Northridge 37.1% and Oakwood 2.2%.")
    return allg.head(10)


# 2. Concentrated child poverty
def high_poverty():
    t = pd.read_csv(PROC / "takeaways_2_concentration.csv")
    fig, ax = d4.figure()
    ax.plot(t.year, t.share_kids_30, color=BLUE, lw=3.2, marker="o", ms=6)
    for y in (2005, 2012, 2024):
        v = t.set_index("year").share_kids_30[y]
        ax.annotate(f"{v:.1f}%", (y, v), xytext=(0, 12), textcoords="offset points", ha="center", fontsize=d4.LABEL_PT,
                    bbox=dict(facecolor=d4.BG, edgecolor="none", pad=1), **BOLD)
    ax.set_ylim(0, 25)
    ax.set_yticks(range(0, 26, 5), [f"{v}%" for v in range(0, 26, 5)])
    ax.set_xticks([2005, 2008, 2012, 2016, 2020, 2024])
    ax.set_xlim(2004.2, 2024.9)
    out(fig, "02-high-poverty-districts", [(y, v, "Share of children") for y, v in zip(t.year, t.share_kids_30)],
        cadence="yearly", title="Fewer children live in high-poverty districts",
        caption="Share of U.S. children ages 5 to 17 who live in a school district where 30% or more of children are in "
                "poverty, yearly.",
        alt="Line chart of the share of U.S. children ages 5 to 17 living in a school district where 30% or more of children "
            "are in poverty, 2005 to 2024. It was 8.2% in 2005, rose to 20.5% in 2012, and fell to 4.3% in 2024.")


# 3. Largest districts
SHORT = {"New York City Department Of Education": "New York City", "Los Angeles Unified School District": "Los Angeles",
         "Dade County School District": "Miami-Dade", "Clark County School District": "Clark County (Las Vegas)",
         "Broward County School District": "Broward County (Fort Lauderdale)",
         "Hillsborough County School District": "Hillsborough (Tampa)", "Houston Independent School District": "Houston",
         "Orange County School District": "Orange County (Orlando)", "Philadelphia City School District": "Philadelphia",
         "Palm Beach County School District": "Palm Beach County", "Hawaii Department of Education": "Hawaii (statewide)",
         "Wake County Schools": "Wake County (Raleigh)", "Fairfax County Public Schools": "Fairfax County, VA",
         "Charlotte-Mecklenburg Schools": "Charlotte-Mecklenburg", "Gwinnett County School District": "Gwinnett County, GA",
         "Montgomery County Public Schools": "Montgomery County, MD", "Dallas Independent School District": "Dallas",
         "Duval County School District": "Duval (Jacksonville)",
         "Prince George's County Public Schools": "Prince George\u2019s County, MD",
         "Polk County School District": "Polk County, FL", "Baltimore County Public Schools": "Baltimore County, MD",
         "Cypress-Fairbanks Independent School District": "Cypress-Fairbanks (Houston area)",
         "San Diego City Unified School District": "San Diego",
         "Jefferson County School District": "Jefferson County (Louisville)",
         "Northside Independent School District": "Northside (San Antonio)"}


def largest_districts():
    t = pd.read_csv(PROC / "takeaways_3_largest_districts.csv").sort_values("chg", ascending=False)
    assert len(t) == 25
    H = 1760
    fig, axes = canvas(H)
    words(fig, [("2005\u20132007", d4.TEXT_MUTED), ("2022\u20132024, lower", BLUE), ("2022\u20132024, higher", ORANGE_TEXT)], 60)
    ax = axes(690, 115, 870, 1550)
    ax.set_ylim(24.6, -0.6)
    ax.set_xlim(0, 36)
    ax.set_yticks([])
    ax.set_xticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    ax.grid(True, axis="x")
    rows = []
    for i, r in enumerate(t.itertuples()):
        c = round(r.chg, 1)
        dot, text = (ORANGE, ORANGE_TEXT) if c > 0 else (BLUE, BLUE) if c < 0 else (GRAY, d4.TEXT_MUTED)
        ax.plot([r.r0, r.r1], [i, i], color=d4.GRID, lw=4, zorder=2)
        ax.plot([r.r0], [i], "o", color=GRAY, ms=7.5, zorder=3)
        ax.plot([r.r1], [i], "o", color=dot, ms=8.5, zorder=4)
        ax.annotate(SHORT[r.name], (0, i), xytext=(-8, 0), textcoords="offset points", ha="right", va="center",
                    fontsize=d4.NOTE_PT)
        ax.annotate(signed(r.chg), (max(r.r0, r.r1), i), xytext=(9, 0), textcoords="offset points", va="center",
                    fontsize=d4.NOTE_PT, color=text, bbox=dict(facecolor=d4.BG, edgecolor="none", pad=0.5), **BOLD)
        rows += [("2005 to 2007", r.r0, SHORT[r.name]), ("2022 to 2024", r.r1, SHORT[r.name])]
    out(fig, "03-largest-districts", rows, width="wide", title="Big cities improved; many suburban districts did not",
        caption="Pooled child poverty rate, 2005\u20132007 and 2022\u20132024, for the 25 school districts with the most children. "
                "Sorted by change, in percentage points.",
        alt="Dumbbell chart of the pooled child poverty rate, 2005 to 2007 vs. 2022 to 2024, for the 25 districts with the "
            "most children. Largest drops, in blue: Dallas 7.2 points, Philadelphia 5.3, San Diego 5.2, Los Angeles 4.8, "
            "Miami-Dade 3.4, New York City 3.2. Largest increases, in orange: Cypress-Fairbanks, Houston area, 4.2 points, "
            "Baltimore County 3.1, Prince George's County 3.0, Gwinnett County 3.0, Montgomery County, MD 2.7.")


# 4. Where it rose most
STATES = {"39": "OH", "26": "MI", "29": "MO", "42": "PA", "36": "NY", "27": "MN", "06": "CA", "17": "IL"}


def largest_increases():
    t = pd.read_csv(PROC / "takeaways_4_largest_increases.csv", dtype={"geoid": str})
    assert len(t) == 15 and t.chg.is_monotonic_decreasing
    fig, axes = canvas(1460)
    words(fig, [("Ohio, Michigan and the St. Louis area", BLUE), ("Elsewhere", d4.TEXT_MUTED)], 60)
    ax = axes(550, 115, 1030, 1290)
    ax.set_ylim(14.6, -0.6)
    ax.set_xlim(0, 26)
    ax.set_axis_off()
    rows = []
    for i, r in enumerate(t.itertuples()):
        name = r.name
        for cut in (" School District", " Community Schools", " Public Schools Community District", " Unified", " Central",
                    " Area"):
            name = name.replace(cut, "")
        name = f"{name}, {STATES[r.geoid[:2]]}"
        ax.barh(i, r.chg, height=0.68, color=BLUE if r.geoid[:2] in ("39", "26", "29") else GRAY)
        ax.annotate(name.replace("Community Unit 201-U", "Community\nUnit 201-U").replace(" (Spring", "\n(Spring"), (0, i), xytext=(-8, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=d4.NOTE_PT, linespacing=1.05,
                    annotation_clip=False)
        t1 = ax.annotate(f"+{r.chg:.1f}", (r.chg, i), xytext=(5, 0), textcoords="offset points", va="center",
                         fontsize=d4.NOTE_PT, **BOLD)
        ax.annotate(f"({r.r0:.1f}% to {r.r1:.1f}%)", (1, 0.5), xycoords=t1, xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=d4.NOTE_PT)
        rows += [("2005 to 2007", r.r0, name), ("2022 to 2024", r.r1, name), ("change", r.chg, name)]
    out(fig, "04-largest-increases", rows, width="wide", title="Where child poverty rose most",
        caption="Change in pooled child poverty rate, 2005\u20132007 to 2022\u20132024, in percentage points. Districts with "
                "5,000 or more children in both periods.",
        alt="Bar chart of the 15 largest increases in pooled child poverty rate, 2005 to 2007 to 2022 to 2024, in percentage "
            "points, for districts with 5,000 or more children. Nine, in blue, are in Ohio, Michigan and the St. Louis area. "
            "Youngstown, OH rose 14.0 points, from 34.9% to 48.9%. Warren, OH rose 13.5, Riverview Gardens, MO 13.1, "
            "Eastpointe, MI 12.0, Euclid, OH 10.0, Canton, OH 9.9, Hazelwood, MO 8.9, Flint, MI 8.8 and Detroit, MI 8.4, "
            "from 37.6% to 46.0%.")


# 5. The Mississippi Delta
def delta_lines(stem, t, fmt, first, last, setup, **meta):
    fig, ax = d4.figure()
    rows = []
    for col, name, line, text in (("delta", "Mississippi\nDelta", BLUE, BLUE), ("mississippi", "Mississippi", ORANGE, ORANGE_TEXT),
                                  ("us", "United States", GRAY, d4.TEXT_MUTED)):
        v = t[col]
        ax.plot(t.index, v, color=line, lw=3.2, zorder=4 if col == "delta" else 3, clip_on=False)
        ax.annotate(f"{name}\n{fmt(v.iloc[-1])}", (last, v.iloc[-1]), xytext=(10, 0), textcoords="offset points",
                    va="center", fontsize=d4.TICK_PT, color=text, linespacing=1.15, annotation_clip=False, **BOLD)
        rows += [(y, x, name.replace("\n", " ")) for y, x in v.items()]
    ax.set_xlim(first - 0.3, last)
    setup(ax)
    out(fig, stem, rows, cadence="yearly", **meta)


def delta():
    t = pd.read_csv(PROC / "takeaways_6_delta_poverty.csv", index_col="year")

    def poverty_axes(ax):
        ax.set_ylim(0, 60)
        ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
        ax.set_xticks([2005, 2010, 2015, 2020, 2024])
    delta_lines("05a-delta-child-poverty", t, lambda v: f"{v:.1f}%", 2005, 2024, poverty_axes,
                title="The Mississippi Delta: high child poverty, every year",
                caption="Child poverty rate, ages 5 to 17, yearly. Delta: the 13 school districts in the 10 core Delta counties "
                        "with comparable figures for every year from 2005 to 2024.",
                alt="Line chart of the child poverty rate, ages 5 to 17, 2005 to 2024. The 13 Mississippi Delta school "
                    "districts together, in blue, range from 38.6% to 51.4% and are at 43.4% in 2024. Mississippi, in orange, "
                    "is at 23.8% in 2024 and the United States, in gray, at 14.4%.")

    lf = pd.read_csv(PROC / "takeaways_6_delta_labor_force.csv", index_col="year")
    idx = 100 * (lf / lf.loc[1990] - 1)

    def labor_axes(ax):
        d4.zero_line(ax)
        ax.spines["bottom"].set_visible(False)
        ax.set_ylim(-45, 45)
        ax.set_yticks([-40, -20, 0, 20, 40], ["\u221240%", "\u221220%", "0%", "+20%", "+40%"])
        ax.set_xticks([1990, 2000, 2010, 2020, 2025])
    delta_lines("05b-delta-labor-force", idx, lambda v: signed(v) + "%", 1990, 2025, labor_axes, through="2025-12-31",
                source="U.S. Bureau of Labor Statistics, Local Area Unemployment Statistics",
                title="The Delta\u2019s workforce has been shrinking for decades",
                caption="Change in civilian labor force since 1990, annual average, not seasonally adjusted. Delta: the 10 core "
                        "Delta counties.",
                alt="Line chart of the change in civilian labor force since 1990, annual average, to 2025. The United States, in "
                    "gray, grew 35.7%. Mississippi, in orange, grew 10.3%. The 10 core Delta counties, in blue, fell 38.8%, "
                    "from 101,004 people in 1990 to 61,828 in 2025.")


# 6. Official line and SPM. Orange is the official measure and blue the SPM, as in the post's words.
def above_the_line():
    d = pd.read_csv(PROC / "p60_287_children_income_to_poverty.csv")
    fig, axes = canvas(1150)
    words(fig, [("Official measure", ORANGE_TEXT), ("Supplemental Poverty Measure (SPM)", BLUE)], 60)
    ax = axes(20, 130, 1560, 880)
    rows = []
    for i, r in enumerate(d.itertuples()):
        for dx, v, c, text, name in ((-0.23, r.official, ORANGE, ORANGE_TEXT, "Official measure"),
                                     (0.23, r.spm, BLUE, BLUE, "SPM")):
            ax.bar(i + dx, v, width=0.44, color=c)
            ax.annotate(f"{v:.1f}%", (i + dx, v), xytext=(0, 5), textcoords="offset points", ha="center",
                        fontsize=d4.NOTE_PT, color=text)
            rows.append(("2024", v, f"{name}: {r.band}"))
    ax.set_xlim(-0.55, len(d) - 0.45)
    ax.set_ylim(0, 41)
    ax.set_xticks(range(len(d)), [b.replace(" to ", " to\n").replace(" or ", " or\n").replace("Under ", "Under\n")
                                  for b in d.band], fontsize=d4.TICK_PT, color=d4.TEXT)
    ax.set_yticks([])
    ax.axvline(1.5, color=d4.TEXT_MUTED, ls=(0, (3, 3)), lw=1.2)
    ax.text(1.56, 39.5, "the poverty line", color=d4.TEXT_MUTED, fontsize=d4.TICK_PT, va="center")
    out(fig, "06-just-above-the-line", rows, title="Just above the line", width="wide",
        source="U.S. Census Bureau, Poverty in the United States: 2024 (P60-287), Table B-5",
        caption="Percent of children under 18, by family resources compared with their poverty line, 2024.",
        alt="Grouped bar chart of children under 18 by family resources compared with their poverty line, 2024. Under the "
            "official measure, in orange, 14.3% are below the line and 19.3% more are between the line and twice the line. "
            "Under the Supplemental Poverty Measure, in blue, 13.7% are below the line and 35.4% more are between the line "
            "and twice the line.")


def cover(top10):
    """1680x1080: words on the left, chart 1 without district names on the right."""
    fig, axes = canvas(1080, 1680)
    fig.add_artist(plt.Rectangle((140 / 1680, 1 - 338 / 1080), 64 / 1680, 8 / 1080, color=BLUE, transform=fig.transFigure))

    def t(y, s, size, font, c, w):
        fig.text(140 / 1680, 1 - y / 1080, s, fontsize=size * 0.36, family=font, color=c, fontweight=w, va="top")
    t(370, "DATA STORY", 30, "Inter", BLUE, "semibold")
    for i, s in enumerate(["Same county,", "worlds apart"]):
        t(432 + 76 * i, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
    for i, s in enumerate(["Child poverty by", "school district, 2024"]):
        t(610 + 48 * i, s, 36, "Inter", d4.TEXT_MUTED, "normal")
    t(942, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")
    words(fig, HIGH_LOW, 170, x=705, gap=40, size=12)
    ax = axes(1050, 215, 470, 680)
    ax.set_ylim(9.6, -0.6)
    ax.set_xlim(0, 60)
    ax.set_yticks([])
    ax.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"], fontsize=12)
    ax.grid(True, axis="x")
    for i, r in enumerate(top10.itertuples()):
        dumbbell(ax, i, r, 10)
        ax.annotate(r.county, (0, i), xytext=(-9, 0), textcoords="offset points", ha="right", va="center", fontsize=12,
                    annotation_clip=False)
    d4.save(fig, OUT / f"{SLUG}-hero-1680x1080.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    widest = same_county()
    high_poverty()
    largest_districts()
    largest_increases()
    delta()
    above_the_line()
    cover(widest)
    print("built", SLUG)
