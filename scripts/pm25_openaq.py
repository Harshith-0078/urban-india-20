"""Annual mean PM2.5 per city from official monitors (CPCB network), no API key.

    python scripts/pm25_openaq.py Delhi Bengaluru Visakhapatnam

Source: OpenAQ public archive on AWS, which republishes the CPCB real-time feed.
    https://openaq-data-archive.s3.amazonaws.com  (docs.openaq.org/aws/about)

Rules, identical for every city:
  * Period: 1 Mar 2025 to 28 Feb 2026. The feed's current records start on
    19 Feb 2025, so this is the first complete 12 months with every season.
  * Monitors: official stations inside the same city boundary used for roads.
  * Readings <= 0 or >= 1000 ug/m3 are treated as instrument errors.
  * An hour is the mean of its readings; a day needs 16+ hours (CPCB's own rule).
  * A station counts if it has 75%+ valid days overall and 50%+ in every quarter.
  * City value = simple mean of its stations' annual means.
"""
import gzip
import io
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
STATIONS = ROOT / "data/raw/cpcb_stations.csv"
OUT_STATIONS = ROOT / "data/raw/pm25_station_means.csv"
OUT_CITIES = ROOT / "data/raw/pm25_city_means.csv"
BUCKET = "https://openaq-data-archive.s3.amazonaws.com/"
START, END = pd.Timestamp("2025-03-01"), pd.Timestamp("2026-02-28")
MIN_HOURS, MIN_DAYS, MIN_QUARTER = 16, 0.75, 0.50
local = threading.local()


def get(url, **kw):
    if not hasattr(local, "session"):
        local.session = requests.Session()
    for attempt in range(4):
        try:
            r = local.session.get(url, timeout=30, **kw)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == 3:
                raise


def month_keys(job):
    station, month = job
    prefix = f"records/csv.gz/locationid={station}/year={month:%Y}/month={month:%m}/"
    text = get(BUCKET, params={"list-type": 2, "prefix": prefix}).text
    return re.findall(r"<Key>(.*?)</Key>", text)


def hourly(key):
    """Hourly PM2.5 means from one station-day file."""
    d = pd.read_csv(io.BytesIO(gzip.decompress(get(BUCKET + key).content)))
    d = d[(d.parameter == "pm25") & (d.value > 0) & (d.value < 1000)]
    if d.empty:
        return None
    if set(d.units) != {"µg/m³"}:
        raise ValueError(f"unexpected unit in {key}: {set(d.units)}")
    # Keep Indian local time, so that a "day" is a day in India
    hour = pd.to_datetime(d.datetime.str[:13], format="%Y-%m-%dT%H")
    return d.groupby([d.location_id, hour]).value.agg(["sum", "count"]).reset_index()


def city_result(city, stations, pool):
    boundary = gpd.read_file(ROOT / f"data/raw/boundaries/{city.lower()}.geojson")
    points = gpd.GeoDataFrame(stations, crs=4326,
                              geometry=gpd.points_from_xy(stations.lon, stations.lat))
    inside = stations[points.within(boundary.geometry.iloc[0])].set_index("location_id")
    months = pd.date_range(START, END, freq="MS")
    keys = [k for ks in pool.map(month_keys, [(s, m) for s in inside.index for m in months])
            for k in ks]
    parts = [p for p in pool.map(hourly, keys) if p is not None]
    h = pd.concat(parts).groupby(["location_id", "datetime"])[["sum", "count"]].sum()
    h = (h["sum"] / h["count"]).rename("pm25").reset_index()
    h["day"] = h.datetime.dt.normalize()
    h = h[h.day.between(START, END)]
    daily = h.groupby(["location_id", "day"]).pm25.agg(["mean", "count"]).reset_index()
    daily = daily[daily["count"] >= MIN_HOURS]

    n_days = (END - START).days + 1
    quarters = pd.Series(pd.date_range(START, END)).dt.to_period("Q-FEB").value_counts()
    rows = []
    for sid, meta in inside.iterrows():
        d = daily[daily.location_id == sid]
        per_q = d.day.dt.to_period("Q-FEB").value_counts().reindex(quarters.index).fillna(0)
        ok = len(d) >= MIN_DAYS * n_days and (per_q / quarters).min() >= MIN_QUARTER
        rows.append({"city": city, "location_id": sid, "station": meta.station,
                     "valid_days": len(d), "worst_quarter_pct": round((per_q / quarters).min() * 100),
                     "pm25_mean": round(d["mean"].mean(), 1) if len(d) else None, "used": ok})
    return pd.DataFrame(rows)


def main(cities):
    stations = pd.read_csv(STATIONS)
    with ThreadPoolExecutor(32) as pool:
        new = pd.concat([city_result(c, stations, pool) for c in cities])
    if OUT_STATIONS.exists():
        old = pd.read_csv(OUT_STATIONS)
        new = pd.concat([old[~old.city.isin(cities)], new])
    new.to_csv(OUT_STATIONS, index=False)
    used = new[new.used]
    summary = used.groupby("city").pm25_mean.agg(
        pm25_ug_m3="mean", lowest_station="min", highest_station="max", stations_used="count").round(1)
    summary["stations_found"] = new.groupby("city").size()
    summary = summary.reindex(new.city.unique())
    summary["period"] = f"{START.date()} to {END.date()}"
    summary.to_csv(OUT_CITIES)
    print(summary.to_string())


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
