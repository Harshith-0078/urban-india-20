"""Build the website's data and dark maps in docs/ from the project files.

    python scripts/build_website.py          # everything (needs the map data; downloads it if not cached)
    python scripts/build_website.py data     # only docs/data.js, keeps the maps

The page itself is docs/index.html. GitHub Pages serves the docs folder.
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import geopandas as gpd
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
# City names in the main local script, with the language code
LOCAL = {"Delhi": ("hi", "दिल्ली"), "Mumbai": ("mr", "मुंबई"), "Bengaluru": ("kn", "ಬೆಂಗಳೂರು"), "Chennai": ("ta", "சென்னை"),
         "Hyderabad": ("te", "హైదరాబాద్"), "Kolkata": ("bn", "কলকাতা"), "Pune": ("mr", "पुणे"), "Ahmedabad": ("gu", "અમદાવાદ"),
         "Surat": ("gu", "સુરત"), "Jaipur": ("hi", "जयपुर"), "Lucknow": ("hi", "लखनऊ"), "Indore": ("hi", "इंदौर"),
         "Nagpur": ("mr", "नागपूर"), "Coimbatore": ("ta", "கோயம்புத்தூர்"), "Visakhapatnam": ("te", "విశాఖపట్నం"),
         "Bhubaneswar": ("or", "ଭୁବନେଶ୍ୱର"), "Kochi": ("ml", "കൊച്ചി"), "Vijayawada": ("te", "విజయవాడ"),
         "Mysuru": ("kn", "ಮೈಸೂರು"), "Bhopal": ("hi", "भोपाल")}


def draw(city):
    import geo_pipeline
    (DOCS / "maps").mkdir(parents=True, exist_ok=True)
    return geo_pipeline.maps([city], geo_pipeline.DARK, DOCS / "maps")


def outline(city):
    """The city boundary as an SVG path. One unit is one km, so all cities share a scale."""
    b = gpd.read_file(ROOT / f"data/raw/boundaries/{city.lower()}.geojson")
    b = b.to_crs(b.estimate_utm_crs())
    shape = b.geometry.iloc[0].buffer(80).buffer(-80).simplify(70)
    x0, y0, x1, y1 = shape.bounds
    parts = [p for p in getattr(shape, "geoms", [shape]) if p.area > 3e5]
    rings = [ring for p in parts for ring in [p.exterior, *(h for h in p.interiors if h.envelope.area > 1e6)]]
    path = "".join("M" + "L".join(f"{(x - x0) / 1000:.2f} {(y1 - y) / 1000:.2f}" for x, y in list(ring.coords)[:-1]) + "Z"
                   for ring in rings)
    return dict(w=round((x1 - x0) / 1000, 2), h=round((y1 - y0) / 1000, 2), path=path, area=round(b.area.iloc[0] / 1e6))


def blank(v):
    return None if pd.isna(v) else v


if __name__ == "__main__":
    master = pd.read_csv(ROOT / "data/processed/urban_india_20_master.csv")
    monitors = pd.read_csv(ROOT / "data/raw/pm25_city_means.csv").set_index("city").stations_used
    old = DOCS / "data.js"
    if "data" in sys.argv:
        saved = json.loads(re.sub(r"^const CITIES = |;\s*$", "", old.read_text(encoding="utf-8")))
        notes = {c["name"]: dict(airport=c["airport"], metro=c["metroDrawn"]) for c in saved}
    else:
        with ProcessPoolExecutor(4) as pool:
            notes = {k: v for part in pool.map(draw, master.city) for k, v in part.items()}
    cities = []
    for r in master.itertuples():
        lang, local = LOCAL[r.city]
        cities.append(dict(
            id=r.city.lower(), name=r.city, lang=lang, local=local, state=r.state, group=r.tier_group,
            **outline(r.city),
            pm25=blank(r.pm25_ug_m3), green=r.green_cover_pct, roads=round(r.road_density_km_sqkm, 1),
            cost=blank(r.cost_of_living_index), pax=round(r.airport_passengers_2025_26 / 1e6, 2), metro=int(r.metro_operational),
            low=[k for k, c in (("pm25", r.pm25_confidence), ("green", r.green_cover_confidence),
                                ("roads", r.road_density_confidence)) if c == "low"],
            monitors=int(monitors[r.city]), gap="" if r.data_gaps == "none" else r.data_gaps.split(": ", 1)[1],
            airport=notes[r.city]["airport"], metroDrawn=notes[r.city]["metro"],
            ratio=round((lambda s: s[0] / s[1])(Image.open(DOCS / f"maps/{r.city.lower()}.webp").size), 4)))
    assert len(cities) == 20 and sum(c["pm25"] is None for c in cities) == 2 and sum(c["cost"] is None for c in cities) == 1
    old.write_text("const CITIES = " + json.dumps(cities, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"docs/data.js: {len(cities)} cities, {old.stat().st_size / 1024:.0f} KB; maps: {len(list((DOCS / 'maps').glob('*.webp')))}")
