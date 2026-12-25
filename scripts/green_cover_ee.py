"""Green cover from Dynamic World V1, computed from Python (used in Colab).

Same method as gee/green_cover_analysis.js: each 10 m pixel takes its most common
class of 2025; green = trees + grass + shrub, as a % of all classified pixels.
Each city is split into small tiles, so no single request is big enough to time out.
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ee
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box, mapping

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/green_cover_dynamic_world.csv"
YEAR = 2025
TILE_DEG = 0.05  # about 5 km
CLASSES = ["water", "trees", "grass", "flooded_vegetation", "crops",
           "shrub_and_scrub", "built", "bare", "snow_and_ice"]
GREEN = ["trees", "grass", "shrub_and_scrub"]


def connect(project):
    """Sign in, and explain the usual setup problems in plain words."""
    try:
        ee.Authenticate()
        ee.Initialize(project=project)
        assert ee.Number(1).add(1).getInfo() == 2
    except Exception as error:
        print("NOT CONNECTED. Copy this message to Claude:\n")
        print(type(error).__name__, "-", str(error)[:600])
        raise SystemExit("Earth Engine setup is not finished") from None
    print("CONNECTED to Earth Engine with project", project)


def tiles(polygon):
    west, south, east, north = polygon.bounds
    for x in np.arange(west, east, TILE_DEG):
        for y in np.arange(south, north, TILE_DEG):
            part = polygon.intersection(box(x, y, x + TILE_DEG, y + TILE_DEG))
            if not part.is_empty and part.area > 0:
                if part.geom_type == "GeometryCollection":  # edges touching: keep areas only
                    for piece in part.geoms:
                        if piece.area > 0:
                            yield piece
                else:
                    yield part


def tile_areas(tile):
    """Sq km of each class inside one tile."""
    region = ee.Geometry(mapping(tile), None, False)
    label = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(region)
             .filterDate(f"{YEAR}-01-01", f"{YEAR + 1}-01-01").select("label").mode())
    area = ee.Image.cat([label.eq(i).multiply(ee.Image.pixelArea()).divide(1e6).rename(name)
                         for i, name in enumerate(CLASSES)])
    request = area.reduceRegion(reducer=ee.Reducer.sum(), geometry=region, crs="EPSG:4326",
                                scale=10, maxPixels=1e9)
    for attempt in range(5):
        try:
            return request.getInfo()
        except ee.EEException:
            if attempt == 4:
                raise
            time.sleep(2 ** attempt * 3)  # busy or rate limited: wait and retry


def green_cover(cities=None):
    """Calculate the given cities, or every city that has no result yet.

    Saves after each city, so running it again continues where it stopped.
    """
    table = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame({"city": []})
    if not cities:
        every = pd.read_csv(ROOT / "data/raw/cities.csv").city
        cities = [c for c in every if c not in set(table.city)]
    for number, city in enumerate(cities, 1):
        b = gpd.read_file(ROOT / f"data/raw/boundaries/{city.lower()}.geojson")
        parts = list(tiles(b.geometry.iloc[0]))
        print(f"[{number} of {len(cities)}] {city}: {len(parts)} tiles ...", end=" ", flush=True)
        with ThreadPoolExecutor(8) as pool:
            km2 = pd.DataFrame(list(pool.map(tile_areas, parts)))[CLASSES].fillna(0).sum()
        total, green = km2.sum(), km2[GREEN].sum()
        boundary = b.to_crs(b.estimate_utm_crs()).area.iloc[0] / 1e6
        row = {"city": city, "year": YEAR, "green_cover_pct": 100 * green / total,
               "trees_only_pct": 100 * km2.trees / total,
               "green_plus_crops_pct": 100 * (green + km2.crops) / total,
               "boundary_sqkm": boundary, "classified_pct_of_boundary": 100 * total / boundary,
               **km2.to_dict()}
        table = pd.concat([table[table.city != city], pd.DataFrame([row]).round(4)])
        table.to_csv(OUT, index=False)
        print(f"green cover {row['green_cover_pct']:.1f}%", flush=True)
    print("\n===== COPY EVERYTHING BELOW THIS LINE TO CLAUDE =====")
    print(OUT.read_text())


if __name__ == "__main__":
    connect(sys.argv[1])
    green_cover(sys.argv[2:])
