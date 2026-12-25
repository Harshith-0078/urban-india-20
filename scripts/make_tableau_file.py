"""Make the file used in Tableau Public from the clean master table.

    python scripts/make_tableau_file.py

Same values, with simple column names, a map point for each city and ready-made
"About" texts (value, unit, confidence) for the tooltips. Blanks stay blank.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tableau/urban_india_20_tableau.csv"
m = pd.read_csv(ROOT / "data/processed/urban_india_20_master.csv")
monitors = pd.read_csv(ROOT / "data/raw/pm25_city_means.csv").set_index("city").stations_used


def about(value, text, confidence, extra=""):
    if pd.isna(value):
        return "No data"
    notes = [n for n in (extra, "low confidence" if confidence == "low" else "") if n]
    return text.format(value) + (f" ({', '.join(notes)})" if notes else "")


rows = []
for r in m.itertuples():
    b = gpd.read_file(ROOT / f"data/raw/boundaries/{r.city.lower()}.geojson").to_crs(4326)
    point = b.geometry.iloc[0].representative_point()  # always inside the boundary
    n = monitors.get(r.city)
    pax = r.airport_passengers_2025_26 / 1e6
    rows.append({
        "City": r.city, "State": r.state, "Group": r.tier_group,
        "Latitude": round(point.y, 4), "Longitude": round(point.x, 4),
        "PM25": r.pm25_ug_m3, "Green cover": r.green_cover_pct, "Road density": r.road_density_km_sqkm,
        "Living cost": r.cost_of_living_index, "Airport passengers": round(pax, 3),
        "Metro running": "Yes" if r.metro_operational else "No",
        "About PM25": about(r.pm25_ug_m3, "{:.1f} µg/m³", r.pm25_confidence,
                            "" if pd.isna(r.pm25_ug_m3) else f"{n:.0f} monitor" + ("s" if n != 1 else "")),
        "About green cover": about(r.green_cover_pct, "{:.1f}% of the city", r.green_cover_confidence),
        "About roads": about(r.road_density_km_sqkm, "{:.1f} km per sq km", r.road_density_confidence),
        "About living cost": about(r.cost_of_living_index, "₹{:,.0f} a month, without rent", r.cost_of_living_confidence),
        "About airport": about(pax, "{:.1f} million passengers a year" if pax >= 1 else "{:.2f} million passengers a year",
                               r.airport_confidence),
    })

out = pd.DataFrame(rows)
assert len(out) == 20 and out.City.is_unique
assert out.isna().sum().sum() == 3, "expected exactly the three documented blanks"
out.to_csv(OUT, index=False, encoding="utf-8-sig")  # this form lets Excel and Tableau read µ and ₹
print(f"Saved {OUT.relative_to(ROOT).as_posix()}: {len(out)} cities, 3 blanks (PM2.5 Kochi and Mysuru, living cost Visakhapatnam)")
