"""Build the website's data and dark maps in docs/ from the project files.

    python scripts/build_website.py          # everything (needs the map data; downloads it if not cached)
    python scripts/build_website.py data     # only docs/data.js, keeps the maps; also run this after editing style.css or app.js

The page itself is docs/index.html. GitHub Pages serves the docs folder.
"""
import hashlib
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


# India's land area, following the Survey of India's official boundary (DataMeet community, CC0)
INDIA = "https://raw.githubusercontent.com/datameet/maps/master/Country/india-composite.geojson"
CONIC = "+proj=lcc +lat_1=12.5 +lat_2=35.2 +lat_0=24 +lon_0=80 +datum=WGS84 +units=km"  # usual projection for maps of India


def india(cities):
    """The country as an SVG path and each city's place on it, in tens of km."""
    saved = ROOT / "data/raw/india_outline.geojson"  # a slim copy, so the 10 MB original is downloaded only once
    if not saved.exists():
        slim = gpd.read_file(INDIA).to_crs(CONIC).union_all().buffer(1).simplify(2)
        gpd.GeoDataFrame(geometry=[slim], crs=CONIC).to_crs(4326).to_file(saved, driver="GeoJSON", COORDINATE_PRECISION=4)
    land = gpd.read_file(saved).to_crs(CONIC).union_all().simplify(4)
    x0, y0, x1, y1 = land.bounds
    spot = lambda x, y: f"{(x - x0) / 10:.1f} {(y1 - y) / 10:.1f}"
    path = "".join("M" + "L".join(spot(*p[:2]) for p in list(part.exterior.coords)[:-1]) + "Z"
                   for part in getattr(land, "geoms", [land]) if part.area > 60)
    points = {}
    for city in cities:
        b = gpd.read_file(ROOT / f"data/raw/boundaries/{city.lower()}.geojson").to_crs(CONIC)
        assert land.buffer(10).contains(b.geometry.iloc[0].representative_point()), city
        x, y = spot(*b.geometry.iloc[0].representative_point().coords[0]).split()
        points[city] = dict(x=float(x), y=float(y), area=round(b.to_crs(b.estimate_utm_crs()).area.iloc[0] / 1e6))
    return dict(w=round((x1 - x0) / 10, 1), h=round((y1 - y0) / 10, 1), path=path), points


def blank(v):
    return None if pd.isna(v) else v


if __name__ == "__main__":
    master = pd.read_csv(ROOT / "data/processed/urban_india_20_master.csv")
    monitors = pd.read_csv(ROOT / "data/raw/pm25_city_means.csv").set_index("city").stations_used
    old = DOCS / "data.js"
    if "data" in sys.argv:
        saved = json.loads(re.search(r"const CITIES = (.*);", old.read_text(encoding="utf-8")).group(1))
        notes = {c["name"]: dict(airport=c["airport"], metro=c["metroDrawn"]) for c in saved}
    else:
        with ProcessPoolExecutor(4) as pool:
            notes = {k: v for part in pool.map(draw, master.city) for k, v in part.items()}
    country, points = india(master.city)
    cities = []
    for r in master.itertuples():
        lang, local = LOCAL[r.city]
        cities.append(dict(
            id=r.city.lower(), name=r.city, lang=lang, local=local, state=r.state, group=r.tier_group,
            **points[r.city],
            pm25=blank(r.pm25_ug_m3), green=r.green_cover_pct, roads=round(r.road_density_km_sqkm, 1),
            cost=blank(r.cost_of_living_index), pax=round(r.airport_passengers_2025_26 / 1e6, 2), metro=int(r.metro_operational),
            low=[k for k, c in (("pm25", r.pm25_confidence), ("green", r.green_cover_confidence),
                                ("roads", r.road_density_confidence)) if c == "low"],
            monitors=int(monitors[r.city]), gap="" if r.data_gaps == "none" else r.data_gaps.split(": ", 1)[1],
            airport=notes[r.city]["airport"], metroDrawn=notes[r.city]["metro"],
            ratio=round((lambda s: s[0] / s[1])(Image.open(DOCS / f"maps/{r.city.lower()}.webp").size), 4)))
    assert len(cities) == 20 and sum(c["pm25"] is None for c in cities) == 2 and sum(c["cost"] is None for c in cities) == 1
    old.write_text("const INDIA = " + json.dumps(country) + ";\nconst CITIES = " + json.dumps(cities, ensure_ascii=False) + ";\n", encoding="utf-8")
    # Mark each file with a short code of its contents, so browsers never mix a new page with old saved files
    page = DOCS / "index.html"
    stamp = lambda m: f'"{m[1]}?v={hashlib.md5((DOCS / m[1]).read_bytes()).hexdigest()[:8]}"'
    html = re.sub(r'"(style\.css|data\.js|art\.js|app\.js)(?:\?v=\w+)?"', stamp, page.read_text(encoding="utf-8"))
    page.write_text(html, encoding="utf-8")
    print(f"docs/data.js: {len(cities)} cities, {old.stat().st_size / 1024:.0f} KB; maps: {len(list((DOCS / 'maps').glob('*.webp')))}")
