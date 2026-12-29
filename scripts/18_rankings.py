"""Build dist/rankings.html: the 25 school districts with the highest and lowest child poverty rates, for the country and each state, 2024.

Reads the Census Bureau's 2024 school district file (data/raw/saipe/ussd24.txt, fetched by 01_fetch_saipe.py) with its own
parser, and checks it against data/processed/saipe_all_years.csv. Ranks districts with at least 500 children ages 5 to 17.
The page holds each state's highest 25 and lowest 25, which also contain the national lists. The script stops if a published
number does not match.

    .venv/bin/python scripts/18_rankings.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CHECK = ROOT / "data/raw/saipe/ussd24.txt", ROOT / "data/processed/saipe_all_years.csv"
CSS, SRC, OUT = ROOT / "src/native_land/d4tp_chart.css", ROOT / "src/rankings.html", ROOT / "dist/rankings.html"
FLOOR, TOP = 500, 25
STATES = {r.split("|")[0]: r.split("|")[1:] for r in (
    "01|AL|Alabama 02|AK|Alaska 04|AZ|Arizona 05|AR|Arkansas 06|CA|California 08|CO|Colorado 09|CT|Connecticut 10|DE|Delaware "
    "11|DC|District_of_Columbia 12|FL|Florida 13|GA|Georgia 15|HI|Hawaii 16|ID|Idaho 17|IL|Illinois 18|IN|Indiana 19|IA|Iowa "
    "20|KS|Kansas 21|KY|Kentucky 22|LA|Louisiana 23|ME|Maine 24|MD|Maryland 25|MA|Massachusetts 26|MI|Michigan 27|MN|Minnesota "
    "28|MS|Mississippi 29|MO|Missouri 30|MT|Montana 31|NE|Nebraska 32|NV|Nevada 33|NH|New_Hampshire 34|NJ|New_Jersey "
    "35|NM|New_Mexico 36|NY|New_York 37|NC|North_Carolina 38|ND|North_Dakota 39|OH|Ohio 40|OK|Oklahoma 41|OR|Oregon "
    "42|PA|Pennsylvania 44|RI|Rhode_Island 45|SC|South_Carolina 46|SD|South_Dakota 47|TN|Tennessee 48|TX|Texas 49|UT|Utah "
    "50|VT|Vermont 51|VA|Virginia 53|WA|Washington 54|WV|West_Virginia 55|WI|Wisconsin 56|WY|Wyoming").split()}


def read():
    """One row per district: state code, district ID, name, total population, children 5 to 17, those in poverty, file name."""
    out = {}
    for line in RAW.read_text(encoding="latin-1").splitlines():
        m = re.match(r"\s*(\d+)\s+(\d+)\s+(.*?)\s+\d+\s+(\d+)\s+(\d+)\s+ussd24", line)
        assert m, line
        out[m[1].zfill(2) + m[2].zfill(5)] = (m[3], int(m[4]), int(m[5]))
    return out


def main():
    rows = read()
    same = {r["geoid"]: (r["name"], int(r["kids_5_17"]), int(r["kids_pov"])) for r in csv.DictReader(open(CHECK)) if r["year"] == "2024"}
    assert rows == same, "raw file and saipe_all_years.csv differ"
    kids, poor = sum(r[1] for r in rows.values()), sum(r[2] for r in rows.values())
    assert (len(rows), kids, poor, round(100 * poor / kids, 1)) == (13131, 54531695, 7861152, 14.4)
    rate = {k: 100 * p / n for k, (_, n, p) in rows.items() if n}
    published = {"3904378": 37.9, "3904475": 10.0, "3904354": 2.6, "3904380": 25.4, "3904493": 2.2}
    assert {k: round(rate[k], 1) for k in published} == published

    data, ranked = {}, 0
    for fips, (st, name) in STATES.items():
        big = sorted((k for k, r in rows.items() if k[:2] == fips and r[1] >= FLOOR), key=lambda k: (-rate[k], -rows[k][1]))
        ranked += len(big)
        ends = big if len(big) <= 2 * TOP else big[:TOP] + sorted(big, key=lambda k: (rate[k], -rows[k][1]))[:TOP]
        data[st] = {"name": name.replace("_", " "), "n": len(big), "d": [[rows[k][0], rows[k][2], rows[k][1]] for k in ends]}
    assert ranked == sum(r[1] >= FLOOR for r in rows.values())
    html = SRC.read_text()
    for k, v in {"/*__D4CSS__*/": CSS.read_text(), "__N500__": f"{ranked:,}", "__NALL__": f"{len(rows):,}",
                 "__DATA__": json.dumps(data, separators=(",", ":"), ensure_ascii=False)}.items():
        assert html.count(k) == 1, k
        html = html.replace(k, v)
    OUT.write_text(html)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes); {ranked:,} of {len(rows):,} districts ranked")


if __name__ == "__main__":
    main()
