"""Build dist/map.html: the child poverty map in the new site design. dist/index.html (08_build_viz.py) is not changed.

Same data as dist/index.html (data/processed/map_data.json, compressed into the page). The script stops if any value on the
new page differs from the page that is live, or if a 2024 value differs from the Census Bureau's file.

    .venv/bin/python scripts/19_map_v2.py

Address options: ?year=2024  ?state=OH  ?district=3904380  ?view=change&from=2005-2007&to=2022-2024
"""
import base64
import gzip
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS, SRC, LIVE, OUT = ROOT / "src/native_land/d4tp_chart.css", ROOT / "src/map_v2.html", ROOT / "dist/index.html", ROOT / "dist/map.html"


def data_in(page):
    return json.loads(gzip.decompress(base64.b64decode(re.search(r'const DATA_B64 = "([^"]+)"', page)[1])))


def main():
    raw = (ROOT / "data/processed/map_data.json").read_bytes()
    html = SRC.read_text()
    data = f'const DATA_B64 = "{base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()}";'
    for k, v in {"/*__D4CSS__*/": CSS.read_text(), "/*__DATA__*/": data}.items():
        assert html.count(k) == 1, k
        html = html.replace(k, v)
    assert not re.search(r"""(src|href)=["']https?://""", html), "the page must be self-contained"

    new, live = data_in(html), data_in(LIVE.read_text())
    assert new["years"] == live["years"] and new["states"] == live["states"] and new["geo"] == live["geo"] and new["borders"] == live["borders"]
    a, b = {d["id"]: d for d in new["d"]}, {d["id"]: d for d in live["d"]}
    assert a == b, "districts differ from the live map"
    n = sum(len(d["k"]) for d in new["d"])
    i, census, same = new["years"].index(2024), {}, 0
    for line in (ROOT / "data/raw/saipe/ussd24.txt").read_text(encoding="latin-1").splitlines():
        m = re.match(r"\s*(\d+)\s+(\d+)\s+.*?\s+\d+\s+(\d+)\s+(\d+)\s+ussd24", line)
        census[m[1].zfill(2) + m[2].zfill(5)] = (int(m[3]), int(m[4]))
    for k, d in a.items():
        assert (d["k"][i], d["p"][i]) == census[k], k
        same += 1
    OUT.write_text(html)
    print(f"wrote dist/map.html ({OUT.stat().st_size:,} bytes); {n:,} district-years equal the live map; {same:,} districts equal the 2024 Census file")


if __name__ == "__main__":
    main()
