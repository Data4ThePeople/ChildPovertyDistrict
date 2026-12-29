# Child Poverty by School District, 2005 to 2024

An interactive map of the share of school-age children (ages 5 to 17) in families below the official poverty line in every U.S. school district, for each year from 2005 to 2024. It also shows how each district changed over time, with each district's history tied to its current boundaries.

## Live links

- Interactive map: https://data4thepeople.github.io/ChildPovertyDistrict/
- Map in the new site design (used in the posts): https://data4thepeople.github.io/ChildPovertyDistrict/map.html
- Highest and lowest districts, 2024: https://data4thepeople.github.io/ChildPovertyDistrict/rankings.html
- Map and method post: https://www.data4thepeople.com/p/children-poverty-viz/
- Follow-up post, six takeaways: https://www.data4thepeople.com/p/six-takeaways-child-poverty/
- Native land chart: https://data4thepeople.github.io/ChildPovertyDistrict/native-land.html
- Native land method post: https://www.data4thepeople.com/p/child-poverty-native-land/
- Native land post: https://www.data4thepeople.com/p/accountability-is-patriotism-native-land/

## What's here

- `scripts/`: the numbered build pipeline (`01` to `09`), plus helpers (`common.py`, `common_geo.py`, `albers.py`, `check_zips.py`) and the chart and image scripts for the posts (`12` to `14`).
- `src/`: the map's source, `core.js` and `template.html`.
- `dist/index.html`: the first design of the map, one self-contained page. GitHub Pages serves this folder.
- `dist/map.html`: the same data in the new site design. `scripts/19_map_v2.py` builds it from `src/map_v2.html`.
- `dist/rankings.html`: the 25 districts with the highest and lowest rates, for the country and each state, 2024. `scripts/18_rankings.py` builds it from `src/rankings.html`.
- `dist/native-land.html`: a chart of child poverty in the 144 school districts on Native land and in all other districts, 2024. `scripts/16_native_land.py` builds it from `src/native_land/`, and `scripts/17_native_land_pictures.py` draws the pictures for its two posts.
- `data/processed/`: the cleaned outputs, including every district's yearly series (`district_series.csv`, `saipe_all_years.csv`), the boundary crosswalk (`crosswalk.csv`), the map data (`map_data.json`) and the numbers behind the takeaway charts (`takeaways_*.csv`). Raw downloads go to `data/raw/`, which is not committed.
- `posts/`: the text and images for the two posts.
- `analysis/saipe-poverty-definition.md`: notes on the poverty measure SAIPE uses.
- `DATASETS.md`: what each dataset is, where it comes from, and its known traps.
- `Child Poverty by School District, 2024.pdf`: the method of the first version of the map, published June 9, 2026, with 2024 only.
- `video/`: scripts and output for a short tutorial video and its thumbnail.
- `assets/`: logos used in the map.

## Data sources

| Agency | Dataset | Used for |
|---|---|---|
| U.S. Census Bureau | Small Area Income and Poverty Estimates (SAIPE), school district files | Children ages 5 to 17 and children in poverty, each district, each year |
| U.S. Census Bureau | TIGER/Line school district boundaries (unified, elementary, secondary, and the administrative layer for Vermont supervisory unions) | Matching each SAIPE year to the boundaries it used, and testing which districts kept the same shape |
| U.S. Census Bureau | Cartographic boundary files, 2025 | Drawing the map |
| U.S. Census Bureau | 2020 Census blocks (TIGER `tabblock20`) and 2020 redistricting data (residents under 18) | Weighting boundary overlaps |
| U.S. Census Bureau | Current Population Survey, report P60-287, Table B-5 | National income-to-poverty figures for children, typed from the report |
| National Center for Education Statistics | School District Geographic Relationship File, 2025 | Which districts have at least 75% of their land on Native land |
| U.S. Bureau of Labor Statistics | Local Area Unemployment Statistics, county labor force | One takeaway chart (read from a separate Data 4 The People project) |

The ACS 5-year 2020-2024 table B17024 is also fetched by `scripts/10_fetch_acs.py` and `scripts/11_build_acs.py`, but it is parked: the map does not use it. See `DATASETS.md`.

## How to rebuild

Requirements: Python 3 with pandas, numpy, geopandas, pyogrio, shapely, pyarrow, requests, matplotlib and Pillow. `scripts/08_build_viz.py` also uses headless Chrome and macOS `jsc` to check the built page. The video scripts need ffmpeg.

Keys and settings are read from a private env file outside the repo, never from the repo:

- `CENSUS_API_KEY`: a Census API key, needed by `03_fetch_blocks.py` (and the parked `10_fetch_acs.py`).
- `D4TP_CONTACT_EMAIL`: a contact address for the download User-Agent.

Run the pipeline in order from the repo root:

```sh
python scripts/01_fetch_saipe.py      # SAIPE school district files, parsed to one CSV
python scripts/02_fetch_geo.py        # TIGER/Line and cartographic boundary files
python scripts/03_fetch_blocks.py     # 2020 blocks and residents under 18
python scripts/check_zips.py          # optional: delete corrupt zips so a re-run fetches them again
python scripts/04_assign_blocks.py    # place each block in its district for every boundary vintage
python scripts/05_match_vintages.py   # match each SAIPE year to its boundary file
python scripts/06_crosswalk.py        # tie each district's history to current boundaries
python scripts/07_build_data.py       # map data: series plus simplified, projected shapes
python scripts/08_build_viz.py        # build dist/index.html and check it in headless Chrome
python scripts/09_tieout.py           # recompute and cross-check the numbers; exits non-zero on a mismatch
```

Post charts and images, after the steps above:

```sh
python scripts/14_takeaways.py        # takeaway charts and their numbers (needs ../laus/data/laus_county_lf.parquet)
python scripts/12_hero.py             # header image for the map post
```

Native land chart:

```sh
python scripts/16_native_land.py      # build dist/native-land.html; stops if a published number does not match
```

New map and rankings table:

```sh
python scripts/19_map_v2.py          # build dist/map.html; stops if a value differs from dist/index.html or the 2024 Census file
python scripts/18_rankings.py        # build dist/rankings.html; stops if a published number does not match
```

Pushing a change to `dist/` on `main` republishes the map through `.github/workflows/pages.yml`.

## Method notes

- The map uses 2005 to 2024. In 1995, 1997 and 2001 to 2004, each district's number moves with its county, so a district's change is its county's change. Those years are left out.
- A 2024 district counts as the same place as a district in an earlier year when at least 95% of its children (by 2020 Census blocks) were in that earlier district, and at least 95% of the earlier district's children are in today's district. Merged districts are added up exactly. Splits and redrawn districts are not estimated; their history starts when the current shape began.
- Single years can jump, so the change view compares three-year pooled rates. A district needs at least 100 children a year in both periods to be shaded, and at least 500 to be ranked.
- SAIPE numbers are model estimates, and the Census Bureau does not publish a margin of error for each district. Small differences between districts and exact ranks should not be read as real.
- The rate uses the official poverty measure, which counts pretax cash income and leaves out SNAP, housing aid and tax credits.

Data 4 The People
