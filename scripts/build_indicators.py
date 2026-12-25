"""Combine every raw source into one table and one source log.

    python scripts/build_indicators.py

Missing values stay blank. Nothing is estimated or filled in.
"""
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data/raw"
INDICATORS = ["pm25_ug_m3", "green_cover_pct", "road_density_km_sqkm",
              "metro_operational", "airport_operational", "cost_of_living_index"]
BOUNDARY = "Boundary file in data/raw/boundaries"
PILOT = {"Delhi", "Bengaluru", "Visakhapatnam"}  # collected a day before the other cities
WEAK_BOUNDARY = {"Indore": "Boundary covers only the older city (117 sq km)",
                 "Surat": "Boundary is a 12 km circle, not the official limits"}


def read(name):
    path = RAW / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


log = read("manual_indicators.csv").to_dict("records")

for r in read("pm25_city_means.csv").dropna(subset="pm25_ug_m3").itertuples():
    few = r.stations_used < 3
    log.append(dict(
        city=r.city, indicator="pm25_ug_m3", value=r.pm25_ug_m3, unit="µg/m³", reference_year=r.period,
        source_name="CPCB monitors via the OpenAQ archive",
        source_url="https://openaq-data-archive.s3.amazonaws.com", date_accessed="2026-12-24" if r.city in PILOT - {"Delhi"} else "2026-12-25",
        method_or_boundary=f"Mean of station annual means. {BOUNDARY}",
        confidence="low" if few else "high",
        notes=f"{r.stations_used} of {r.stations_found} stations passed the completeness rule; "
              f"station range {r.lowest_station} to {r.highest_station}"))

for r in read("road_density_osm.csv").itertuples():
    log.append(dict(
        city=r.city, indicator="road_density_km_sqkm", value=r.road_density_km_sqkm, unit="km/km²",
        reference_year=2026, source_name=r.source, source_url="https://overturemaps.org",
        date_accessed="2026-12-24" if r.city in PILOT else "2026-12-25",
        method_or_boundary=f"Drivable public roads / area. {BOUNDARY}",
        confidence="low" if r.city in WEAK_BOUNDARY else "medium",
        notes=f"{r.road_km} km over {r.area_sqkm} sq km. OSM completeness varies by city"
              + (f". {WEAK_BOUNDARY[r.city]}" if r.city in WEAK_BOUNDARY else "")))

# Calculated in Earth Engine by notebooks/green_cover_colab.ipynb
for r in read("green_cover_dynamic_world.csv").itertuples():
    log.append(dict(
        city=r.city, indicator="green_cover_pct", value=round(r.green_cover_pct, 2), unit="%",
        reference_year=int(r.year), source_name="Dynamic World V1 (Google, WRI)",
        source_url="https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1",
        date_accessed="2026-12-25", method_or_boundary=f"Trees + grass + shrub, most common class in year. {BOUNDARY}",
        confidence="high" if r.classified_pct_of_boundary > 95 and r.city not in WEAK_BOUNDARY else "low",
        notes=f"Trees only {r.trees_only_pct:.1f}%; with crops {r.green_plus_crops_pct:.1f}%"
              + (f". {WEAK_BOUNDARY[r.city]}" if r.city in WEAK_BOUNDARY else "")))

# Copied by hand from Numbeo city pages (its terms prohibit automated collection).
# Only cities that already have a road density are added, so the table has no near-empty rows.
collected = set(read("road_density_osm.csv").city)
for r in read("numbeo_cost_of_living.csv").itertuples():
    if r.city in collected and pd.notna(r.single_person_inr_month):
        log.append(dict(
            city=r.city, indicator="cost_of_living_index", value=r.single_person_inr_month,
            unit="₹/month, one person, excluding rent", reference_year=2026, source_name="Numbeo",
            source_url=r.source_url, date_accessed=r.date_accessed,
            method_or_boundary="Numbeo estimate from user-submitted prices", confidence="medium",
            notes="Crowd-sourced snapshot that changes over time. Rent is not included"))

log = pd.DataFrame(log)
unknown = set(log.indicator) - set(INDICATORS)
assert not unknown, f"unknown indicators: {unknown}"
assert not log.duplicated(["city", "indicator"]).any(), "two values for the same city and indicator"
assert log[["value", "source_url", "reference_year"]].notna().all().all(), "a value has no source"

cities = pd.read_csv(RAW / "cities.csv")
order = {c: i for i, c in enumerate(cities.city)}
log = log.sort_values(["city", "indicator"], key=lambda s: s.map(order) if s.name == "city" else s)
log.to_csv(RAW / "source_log.csv", index=False)

wide = log.pivot(index="city", columns="indicator", values="value").reindex(columns=INDICATORS)
table = cities.merge(wide, on="city", how="inner")
table.to_csv(RAW / "all_indicators.csv", index=False)
print(table.drop(columns=["state", "tier_group"]).to_string(index=False))
print("\nStill missing:", {c: int(n) for c, n in table[INDICATORS].isna().sum().items() if n} or "nothing")
