"""Gate 3 check on the raw data. Run after build_indicators.py.

    python scripts/check_data.py
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data/raw"
INDICATORS = {"pm25_ug_m3": (5, 200), "green_cover_pct": (0, 100), "road_density_km_sqkm": (1, 40),
              "metro_operational": (0, 1), "airport_operational": (0, 1),
              "cost_of_living_index": (15_000, 80_000)}
problems = []


def check(ok, text):
    print("PASS" if ok else "FAIL", "-", text)
    if not ok:
        problems.append(text)


cities = pd.read_csv(RAW / "cities.csv")
table = pd.read_csv(RAW / "all_indicators.csv")
log = pd.read_csv(RAW / "source_log.csv")
roads = pd.read_csv(RAW / "road_density_osm.csv").set_index("city")
stations = pd.read_csv(RAW / "pm25_station_means.csv")

check(len(table) == 20 and table.city.is_unique and set(table.city) == set(cities.city), "20 unique cities")
check(cities.tier_group.value_counts().to_dict() ==
      {"Metropolitan": 7, "Growth Hub": 7, "Regional Emerging": 6}, "groups are 7, 7 and 6")
for name, (low, high) in INDICATORS.items():
    v = table[name].dropna()
    check(v.between(low, high).all(), f"{name}: {len(v)} of 20 values, all between {low} and {high}")
check(table.metro_operational.dropna().isin([0, 1]).all() and
      table.airport_operational.dropna().isin([0, 1]).all(), "metro and airport are only 1 or 0")

wide = log.pivot(index="city", columns="indicator", values="value")
filled = table.set_index("city")[list(INDICATORS)].stack().dropna()
check(all(abs(wide.loc[c, i] - v) < 1e-9 for (c, i), v in filled.items()) and len(filled) == len(log),
      f"all {len(log)} values match a line in the source log")
check(log[["source_name", "source_url", "reference_year", "date_accessed", "confidence"]].notna().all().all(),
      "every value has a source, link, year, access date and confidence")
check((log.groupby("indicator").reference_year.nunique() == 1).all(), "one reference period per indicator")

areas = {}
for city in cities.city:
    b = gpd.read_file(RAW / f"boundaries/{city.lower()}.geojson")
    areas[city] = b.to_crs(b.estimate_utm_crs()).area.iloc[0] / 1e6
    if not (len(b) == 1 and b.geometry.is_valid.all()):
        problems.append(f"{city}: bad boundary")
check(all(abs(areas[c] - roads.area_sqkm[c]) < 0.1 for c in areas), "roads use the same boundaries as the files")
check(all(abs(r.road_km / r.area_sqkm - r.road_density_km_sqkm) < 0.01 for r in roads.itertuples()),
      "road density = road length / area")
means = stations[stations.used].groupby("city").pm25_mean.mean().round(1)
pm = table.set_index("city").pm25_ug_m3.dropna()
check(set(means.index) == set(pm.index) and ((means - pm).abs() < 0.11).all(), "PM2.5 = mean of its stations")

missing = {i: table.city[table[i].isna()].tolist() for i in INDICATORS if table[i].isna().any()}
print("\nMissing, left blank:", missing or "nothing")
print("Low confidence:", log[log.confidence == "low"].groupby("indicator").city.apply(list).to_dict())
print("\nGATE 3:", "FAIL" if problems else "PASS" if len(missing.get("green_cover_pct", [])) == 0
      else "WAITING for green cover; everything else passes")
raise SystemExit(bool(problems))
