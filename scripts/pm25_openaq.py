"""Annual mean PM2.5 per city from official monitors (CPCB network), no API key.

    python scripts/pm25_openaq.py Delhi Bengaluru Visakhapatnam

Source: OpenAQ public archive on AWS, which republishes the CPCB real-time feed.
    https://openaq-data-archive.s3.amazonaws.com  (docs.openaq.org/aws/about)

Rules, identical for every city:
  * Period: 1 Mar 2025 to 28 Feb 2026. The feed's current records start on
    19 Feb 2025, so this is the first complete 12 months with every season.
  * Monitors: official stations inside the same city boundary used for roads.
  * Readings <= 0 or >= 1000 ug/m3 are treated as instrument errors.
  * Stuck sensors: 6+ hours in a row with exactly the same value are dropped, and
    so are readings of 985 or more, which these monitors use as fault values.
  * An hour is the mean of its readings; a day needs 16+ hours (CPCB's own rule).
  * A station counts if it has 75%+ valid days overall and 50%+ in every quarter.
  * City value = simple mean of its stations' annual means.
  * A city with no qualifying station stays blank. Nothing is borrowed or estimated.
"""
import gzip
import io
import re
import sys
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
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
CACHE = ROOT / "cache/pm25"  # hourly readings before cleaning; not in Git
STUCK_HOURS = 6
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


def read_hours(city, ids, pool):
    """Hourly PM2.5 for the given stations, downloaded once and then kept in cache/."""
    path = CACHE / f"{city.lower()}.parquet"
    if path.exists():
        h = pd.read_parquet(path)
        if set(h.attrs.get("stations", [])) == {int(i) for i in ids}:
            return h
    months = pd.date_range(START, END, freq="MS")
    keys = [k for ks in pool.map(month_keys, [(s, m) for s in ids for m in months]) for k in ks]
    parts = [p for p in pool.map(hourly, keys) if p is not None]
    if not parts:
        return pd.DataFrame()
    h = pd.concat(parts).groupby(["location_id", "datetime"])[["sum", "count"]].sum()
    h = (h["sum"] / h["count"]).rename("pm25").reset_index()
    h = h[h.datetime.between(START, END + pd.Timedelta(hours=23))].reset_index(drop=True)
    h.attrs["stations"] = [int(i) for i in ids]
    CACHE.mkdir(parents=True, exist_ok=True)
    h.to_parquet(path)
    return h


def stuck(h):
    """True where a sensor repeats one exact value for STUCK_HOURS or more, or a reading of 985 or more."""
    h = h.sort_values(["location_id", "datetime"])
    value = h.pm25.round(3)
    new_run = (value != value.shift()) | (h.location_id != h.location_id.shift())
    run = value.groupby(new_run.cumsum()).transform("size")
    return ((run >= STUCK_HOURS) | (value >= 985)).reindex(h.index).sort_index()


def city_result(city):
    stations = pd.read_csv(STATIONS)
    with ThreadPoolExecutor(16) as pool:
        return station_means(city, stations, pool)


def station_means(city, stations, pool):
    boundary = gpd.read_file(ROOT / f"data/raw/boundaries/{city.lower()}.geojson")
    points = gpd.GeoDataFrame(stations, crs=4326,
                              geometry=gpd.points_from_xy(stations.lon, stations.lat))
    inside = stations[points.within(boundary.geometry.iloc[0])].set_index("location_id")
    h = read_hours(city, inside.index, pool)
    if h.empty:  # no monitor inside the boundary, or none with PM2.5 in the period
        return pd.DataFrame([{"city": city, "location_id": sid, "station": m.station, "valid_days": 0,
                              "worst_quarter_pct": 0, "pm25_mean": None, "stuck_hours_removed": 0,
                              "used": False} for sid, m in inside.iterrows()])
    bad = stuck(h)
    removed = h[bad].groupby("location_id").size()
    h = h[~bad].assign(day=lambda d: d.datetime.dt.normalize())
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
                     "pm25_mean": round(d["mean"].mean(), 1) if len(d) else None,
                     "stuck_hours_removed": int(removed.get(sid, 0)), "used": ok})
    return pd.DataFrame(rows)


def main(cities):
    with ProcessPoolExecutor(4) as pool:
        new = pd.concat([d for d in pool.map(city_result, cities) if len(d)])
    if OUT_STATIONS.exists():
        old = pd.read_csv(OUT_STATIONS)
        new = pd.concat([old[~old.city.isin(cities)], new])
    new.to_csv(OUT_STATIONS, index=False)
    used = new[new.used]
    summary = used.groupby("city").pm25_mean.agg(
        pm25_ug_m3="mean", lowest_station="min", highest_station="max", stations_used="count").round(1)
    order = pd.read_csv(ROOT / "data/raw/cities.csv").city
    summary = summary.reindex([c for c in order if c in set(new.city) | set(cities)])
    summary["stations_found"] = new.groupby("city").size()
    counts = ["stations_used", "stations_found"]
    summary[counts] = summary[counts].fillna(0).astype(int)
    summary["period"] = f"{START.date()} to {END.date()}"
    summary.to_csv(OUT_CITIES)
    print(summary.to_string())


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
