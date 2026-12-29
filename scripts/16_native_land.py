"""Build dist/native-land.html: child poverty in the 144 school districts on Native land and in all other districts, 2024.

Rates come from the SAIPE file already in this project (data/processed/saipe_all_years.csv). The list of districts with at least
75% of their land on Native land is data/processed/native_land_districts.csv. It was worked out for the first version of the chart
(June 28, 2026) from the NCES School District Geographic Relationship File, 2025. The rules are in DATASETS.md.
The Census Bureau lists Puerto Rico, one district, only in the Excel version of the file (ussd24.xls), so its row is typed in below.
The script stops if a published number does not match.

    .venv/bin/python scripts/16_native_land.py
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROC, SRC, OUT = ROOT / "data/processed", ROOT / "src/native_land", ROOT / "dist/native-land.html"
FEW = 4        # rates shared by this many districts or fewer are drawn as dots; the template uses the same number
FIPS = dict(zip("01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split(),
                "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))


# ussd24.xls, last row: children ages 5 to 17, and those in poverty
PUERTO_RICO = dict(id="7200030", name="Puerto Rico", st="PR", pov=192971, pop=386483)


def load():
    native = {r["geoid"]: r for r in csv.DictReader(open(PROC / "native_land_districts.csv"))}
    a, b = [], []
    for r in csv.DictReader(open(PROC / "saipe_all_years.csv")):
        if r["year"] != "2024" or int(r["kids_5_17"]) == 0:
            continue
        row = dict(id=r["geoid"], name=r["name"], st=FIPS[r["geoid"][:2]], pov=int(r["kids_pov"]), pop=int(r["kids_5_17"]))
        row["rate"] = 100 * row["pov"] / row["pop"]
        (a if row["id"] in native else b).append(row)
    b.append(PUERTO_RICO | {"rate": 100 * PUERTO_RICO["pov"] / PUERTO_RICO["pop"]})
    for d in a:
        d.update(share=float(native[d["id"]]["pct_native_land"]), land=native[d["id"]]["main_native_land_area"])
    return a, b


def stats(rows):
    v = np.array(sorted(d["rate"] for d in rows))
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    lo, hi = v[v >= q1 - 1.5 * (q3 - q1)].min(), v[v <= q3 + 1.5 * (q3 - q1)].max()
    return dict(count=len(v), q1=q1, median=med, q3=q3, lo=lo, hi=hi, pooled=100 * sum(d["pov"] for d in rows) / sum(d["pop"] for d in rows))


def main():
    a, b = load()
    n, r = stats(a), stats(b)
    print({k: round(float(v), 2) for k, v in n.items()}, {k: round(float(v), 2) for k, v in r.items()}, sep="\n")
    below = 100 * sum(d["rate"] < n["median"] for d in b) / len(b)
    got = [n["count"], r["count"], round(n["median"], 1), round(r["median"], 1), round(n["pooled"], 1), round(r["pooled"], 1), round(below)]
    assert got == [144, 12983, 22.4, 12.4, 25.6, 14.6, 86], got
    whole = lambda x: math.floor(x + .5)
    bins = [0] * (whole(max(d["rate"] for d in b)) + 1)
    for d in b:
        bins[whole(d["rate"])] += 1
    last = max(k for k, c in enumerate(bins) if c > FEW)
    tail = [[d["name"], d["st"], d["pov"], d["pop"]] for d in sorted(b, key=lambda d: d["rate"]) if bins[whole(d["rate"])] <= FEW]
    data = dict(n={k: round(float(v), 3) for k, v in n.items()}, r={k: round(float(v), 3) for k, v in r.items()}, bins=bins, tail=tail,
                native=[[d["name"], d["st"], d["pov"], d["pop"], d["share"], d["land"]] for d in a])
    html = (SRC / "template.html").read_text()
    for k, v in {"/*__D4CSS__*/": (SRC / "d4tp_chart.css").read_text(), "__NREST__": f"{r['count']:,}", "__WN__": f"{n['pooled']:.1f}",
                 "__WR__": f"{r['pooled']:.1f}", "__DATA__": json.dumps(data, separators=(",", ":"), ensure_ascii=False)}.items():
        assert html.count(k) == 1, k
        html = html.replace(k, v)
    OUT.write_text(html)
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes); shape to {last}%, {len(tail)} dots above it")


if __name__ == "__main__":
    main()
