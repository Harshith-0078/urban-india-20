"""Download OpenStreetMap-derived layers from Overture Maps (AWS, no key).

Overture publishes fixed monthly releases, so re-running gives identical results.
Each city/layer is cached in cache/overture/ and downloaded only once.
"""
import os
from pathlib import Path
from urllib.parse import urlparse

import geopandas as gpd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as pafs

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "2026-12-16.0"
BUCKET = f"overturemaps-us-west-2/release/{RELEASE}/"
CACHE = ROOT / "cache/overture" / RELEASE
LAYERS = {
    "segment": ("theme=transportation/type=segment", ["id", "names", "subtype", "class", "subclass", "road_flags", "rail_flags", "sources"]),
    "infrastructure": ("theme=base/type=infrastructure", ["id", "subtype", "class", "names", "source_tags", "sources"]),
    "water": ("theme=base/type=water", ["id", "subtype", "class", "sources"]),
    "land_use": ("theme=base/type=land_use", ["id", "subtype", "class", "sources"]),
    "land": ("theme=base/type=land", ["id", "subtype", "class", "sources"]),
}
_open = {}


def dataset(layer):
    if layer not in _open:
        proxy = urlparse(os.environ.get("HTTPS_PROXY", ""))
        options = {"scheme": "http", "host": proxy.hostname, "port": proxy.port} if proxy.hostname else None
        s3 = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=options)
        _open[layer] = ds.dataset(BUCKET + LAYERS[layer][0], filesystem=s3)
    return _open[layer]


def load(layer, name, bounds):
    """Features whose bounding box touches bounds (west, south, east, north)."""
    path = CACHE / f"{name}_{layer}.parquet"
    if not path.exists():
        west, south, east, north = bounds
        box = lambda f: pc.field("bbox", f)
        where = (box("xmin") < east) & (box("xmax") > west) & (box("ymin") < north) & (box("ymax") > south)
        table = dataset(layer).to_table(columns=LAYERS[layer][1] + ["geometry"], filter=where)
        frame = table.drop(["geometry"]).to_pandas()
        frame["dataset"] = [s[0]["dataset"] for s in frame.pop("sources")]
        for kind in ("road", "rail"):
            if f"{kind}_flags" in frame:  # e.g. is_under_construction, is_abandoned
                frame[f"{kind}_flags"] = [
                    ",".join(sorted({v for rule in (r if r is not None else []) for v in (rule["values"] if rule["values"] is not None else [])}))
                    for r in frame[f"{kind}_flags"]]
        if "names" in frame:
            frame["name"] = [n["primary"] if n else None for n in frame.pop("names")]
        if "source_tags" in frame:
            frame["iata"] = [dict(t or []).get("iata") for t in frame.pop("source_tags")]
        geometry = gpd.GeoSeries.from_wkb(table["geometry"].cast(pa.binary()).to_pandas())
        CACHE.mkdir(parents=True, exist_ok=True)
        gpd.GeoDataFrame(frame, geometry=geometry, crs=4326).to_parquet(path)
    return gpd.read_parquet(path)
