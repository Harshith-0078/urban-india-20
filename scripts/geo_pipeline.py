"""Boundaries, road density, city maps and the Earth Engine script.

    python scripts/geo_pipeline.py boundaries Delhi Bengaluru Visakhapatnam
    python scripts/geo_pipeline.py roads      Delhi Bengaluru Visakhapatnam
    python scripts/geo_pipeline.py maps       Delhi Bengaluru Visakhapatnam
    python scripts/geo_pipeline.py gee        # writes gee/green_cover_analysis.js

Every step uses the same boundary file, so area, road density and green cover
share one definition of "the city". Settings per city: data/raw/city_geo_config.csv
"""
import json
import sys
from datetime import date
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import osmnx as ox
import numpy as np
import pandas as pd
import shapely
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.patheffects import withStroke
from shapely.geometry import LineString, MultiPolygon, Point, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overture  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "data/raw/city_geo_config.csv"
BOUNDARIES = ROOT / "data/raw/boundaries"
ROADS_CSV = ROOT / "data/raw/road_density_osm.csv"
MASTER = ROOT / "data/processed/urban_india_20_master.csv"
MAPS = ROOT / "visualisations/city_maps"

ox.settings.use_cache = True
ox.settings.cache_folder = str(ROOT / "cache")

FALLBACK_RADIUS_M = 12_000  # about the official area of Surat, the only city that needs it
MAJOR = ["motorway", "trunk", "primary", "secondary"]
DRIVABLE = MAJOR + ["tertiary", "residential", "living_street", "unclassified"]


def slug(city):
    return city.lower().replace(" ", "_")


def config():
    return pd.read_csv(CONFIG, dtype=str, keep_default_na=False).set_index("city")


def polygons_only(geom):
    """Drop stray points/lines that clipping or repair can leave behind."""
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom
    return MultiPolygon([p for g in geom.geoms for p in getattr(g, "geoms", [g])
                         if isinstance(p, Polygon)])


def load_boundary(city):
    return gpd.read_file(BOUNDARIES / f"{slug(city)}.geojson")


# ---------------------------------------------------------------- boundaries
def boundaries(cities):
    BOUNDARIES.mkdir(parents=True, exist_ok=True)
    cfg = config()
    for city in cities:
        row = cfg.loc[city]
        if row.osm_id:
            place = ox.geocode_to_gdf(row.osm_id.split("|"), by_osmid=True)
            geom, method = polygons_only(place.union_all()), f"OSM {row.osm_id.replace('|', ', ')}"
            name = place["display_name"].iloc[0]
        elif row.boundary_url:  # municipal ward map: join the wards, close hairline gaps
            wards = gpd.read_file(row.boundary_url).set_crs(4326, allow_override=True)
            wards = wards.to_crs(wards.estimate_utm_crs()).make_valid()
            joined = wards.buffer(5).union_all().buffer(-5)
            geom = polygons_only(gpd.GeoSeries([joined], crs=wards.crs).to_crs(4326).iloc[0])
            method, name = "DataMeet municipal wards (CC BY-SA 2.5 IN)", city
        else:  # documented fallback: a circle around the city centre
            point = gpd.GeoSeries([Point(float(row.center_lon), float(row.center_lat))], crs=4326)
            utm = point.estimate_utm_crs()
            geom = point.to_crs(utm).buffer(FALLBACK_RADIUS_M).to_crs(4326).iloc[0]
            method, name = f"FALLBACK {FALLBACK_RADIUS_M / 1000:.0f} km buffer", city
        gdf = gpd.GeoDataFrame({"city": [city], "method": [method], "osm_name": [name],
                                "retrieved": [date.today().isoformat()]},
                               geometry=[geom], crs=4326)
        gdf["area_sqkm"] = (gdf.to_crs(gdf.estimate_utm_crs()).area / 1e6).round(2)
        path = BOUNDARIES / f"{slug(city)}.geojson"
        path.unlink(missing_ok=True)
        gdf.to_file(path, driver="GeoJSON")
        print(f"{city}: {gdf.area_sqkm.iloc[0]:.1f} sq km | {method} | {name}")


# --------------------------------------------------------------------- roads
def clip(gdf, b):
    """Same result as gpd.clip, but only cuts features that cross the boundary."""
    poly = b.geometry.iloc[0]
    shapely.prepare(poly)
    whole = shapely.contains_properly(poly, gdf.geometry.values)
    cross = ~whole & shapely.intersects(poly, gdf.geometry.values)
    cut = gdf[cross].copy()
    cut["geometry"] = cut.geometry.intersection(poly)
    return pd.concat([gdf[whole], cut])


def clipped_roads(city):
    """Public drivable roads cut exactly at the boundary, in metres.

    Same road classes as OSMnx's "drive" network. Each road is stored once
    whatever its direction; the two sides of a divided road count separately.
    Roads flagged as under construction or abandoned are left out.
    """
    b = load_boundary(city)
    s = overture.load("segment", slug(city), b.total_bounds)
    s = s[(s.subtype == "road") & s["class"].isin(DRIVABLE) & (s["dataset"] == "OpenStreetMap")
          & ~s.road_flags.str.contains("under_construction|abandoned")]
    utm = b.estimate_utm_crs()
    s = clip(s[["class", "geometry"]].to_crs(utm), b.to_crs(utm))
    return s[s.geom_type.isin(["LineString", "MultiLineString"])], b.to_crs(utm)


def roads(cities):
    rows = []
    for city in cities:
        edges, b = clipped_roads(city)
        area = b.area.iloc[0] / 1e6
        total = edges.length.sum() / 1000
        major = edges[edges["class"].isin(MAJOR)].length.sum() / 1000
        rows.append({"city": city, "area_sqkm": round(area, 2), "road_km": round(total, 1),
                     "major_road_km": round(major, 1),
                     "road_density_km_sqkm": round(total / area, 3),
                     "major_road_density_km_sqkm": round(major / area, 3),
                     "boundary": b["method"].iloc[0], "source": f"Overture Maps {overture.RELEASE} (OpenStreetMap)"})
        print(rows[-1])
    new = pd.DataFrame(rows)
    if ROADS_CSV.exists():
        old = pd.read_csv(ROADS_CSV)
        new = pd.concat([old[~old.city.isin(new.city)], new])
    new.to_csv(ROADS_CSV, index=False)


# ---------------------------------------------------------------------- maps
# Order: ink, muted, paper, green, water, road, major road, metro, airport, sea, land, city boundary
LIGHT = ("#1f1f1d", "#6b6a65", "#fcfcfb", "#a9d3a0", "#9cc7ea", "#c9c7c0", "#7d7b74", "#b5179e", "#d1480f",
         "#e3eff9", "#f3f2ee", "#1f1f1d")
DARK = ("#f1ecdf", "#b4bfd3", "#10203b", "#3c7a64", "#3f6c9f", "#3b5179", "#8a99b8", "#d4705f", "#dc9f60",
        "#1b386680", "#2747788c", "#d6b06a")  # website


def places(city, b):
    """Airports, stations and similar, searched up to about 60 km beyond the city."""
    west, south, east, north = b.total_bounds
    return overture.load("infrastructure", slug(city), (west - 0.6, south - 0.6, east + 0.6, north + 0.6))


def airport(iata, infra):
    """The one airport OSM currently tags with this IATA code."""
    if not iata:
        return None
    found = infra[(infra.subtype == "airport") & (infra.iata == iata)]
    if len(found) > 1:  # e.g. Hyderabad's expansion area carries the same code
        found = found[found["class"] == "international_airport"]
    if len(found) != 1:
        raise ValueError(f"{len(found)} airports tagged iata={iata}")
    return found


def open_metro(row, segments, stations, b):
    """Metro track open to passengers.

    OSM sometimes maps unopened lines as ordinary track. Those lines are listed per
    city in city_geo_config.csv: "not_open" names are dropped, and "partly_open"
    names are kept only within 1 km of a mapped station. "unopened_end" is
    "line name: stations" for track past the last open station.
    """
    m = segments[segments["class"].isin(["subway", "light_rail"])
                 & ~segments.rail_flags.str.contains("under_construction|abandoned")]
    names = m.name.fillna("")
    if row.metro_not_open:
        m = m[~names.str.contains(row.metro_not_open)]
    if row.metro_unopened_end and len(m):
        line, closed = row.metro_unopened_end.split(": ")
        named = stations[stations.name.notna()].reset_index(drop=True)
        nearest = [named.name[named.distance(g).idxmin()] for g in m.geometry.interpolate(0.5, normalized=True)]
        m = m[~(m.name.fillna("").eq(line) & np.isin(nearest, closed.split("|")))]
    if row.metro_partly_open and len(m):
        partly = m.name.fillna("").str.contains(row.metro_partly_open)
        near = m[partly].copy()
        near["geometry"] = near.geometry.intersection(stations.geometry.union_all().buffer(1000))
        # Interchanges on other lines leave stray stubs: keep only the largest connected stretch
        near = near[~near.is_empty]
        stretches = gpd.GeoSeries([near.buffer(50).union_all()], crs=m.crs).explode()
        largest = stretches.iloc[stretches.area.values.argmax()]
        near["geometry"] = near.geometry.intersection(largest)
        m = pd.concat([m[~partly], near])
    m = clip(m[~m.is_empty], b)
    return m[m.geom_type.str.contains("LineString")][["geometry"]]


def shown(values, column, fmt):
    value = values.get(column)
    return "no data" if value is None or pd.isna(value) else fmt(value)


def maps(cities, theme=LIGHT, web=None):
    """Save one PNG per city. With web=folder, save only the map (no title, card or legend) for the website."""
    INK, MUTED, PAPER, GREEN, WATER, ROAD, ROAD_MAJOR, METRO, AIR, SEA, LAND, BORDER = theme
    notes = {}
    MAPS.mkdir(parents=True, exist_ok=True)
    cfg = config()
    table = pd.read_csv(MASTER).set_index("city") if MASTER.exists() else pd.DataFrame()
    pm = ROOT / "data/raw/pm25_city_means.csv"
    monitors = pd.read_csv(pm).set_index("city").stations_used.to_dict() if pm.exists() else {}
    for city in cities:
        edges, b = clipped_roads(city)
        utm, ll = b.crs, load_boundary(city)
        values = table.loc[city] if city in table.index else pd.Series(dtype=object)

        def layer(name, column, wanted, kind="Polygon"):
            d = overture.load(name, slug(city), ll.total_bounds)
            d = d[d[column].isin(wanted) & d.geom_type.str.contains(kind)].to_crs(utm)
            d["geometry"] = d.geometry.make_valid()
            return clip(d, b)[["geometry"]]

        green = pd.concat([
            layer("land_use", "class", ["park", "garden", "grass", "recreation_ground", "golf_course",
                                        "nature_reserve", "national_park", "protected"]),
            layer("land", "subtype", ["forest", "grass", "shrub"])])
        water = layer("water", "subtype", ["lake", "reservoir", "river", "water", "pond", "canal", "ocean"])
        sea = overture.load("water", slug(city), ll.total_bounds)
        sea = sea[sea.subtype.isin(["ocean"]) & sea.geom_type.str.contains("Polygon")].to_crs(utm)
        rivers = layer("water", "class", ["river", "canal"], "LineString")
        infra = places(city, ll)
        points = infra.to_crs(utm)
        points["geometry"] = points.centroid
        inside = points[points.within(b.geometry.iloc[0])]
        stops = inside[inside["class"] == "subway_station"]
        metro = open_metro(cfg.loc[city], overture.load("segment", slug(city), ll.total_bounds).to_crs(utm),
                           points[points["class"] == "subway_station"], b)
        if values.get("metro_operational") == 0:  # track that exists but carries no passengers
            metro = metro.iloc[:0]
        closed = cfg.loc[city].metro_closed_stations.split("|")
        stops = stops[~stops.name.isin(closed)]
        stops = stops[stops.distance(metro.union_all()) < 200] if len(metro) else stops.iloc[:0]
        if len(stops):  # drop depots and loose pieces that no open station touches
            pieces = gpd.GeoSeries([metro.buffer(50).union_all()], crs=utm).explode()
            pieces = pieces[pieces.distance(stops.union_all()) < 200]
            metro = metro[metro.intersects(pieces.union_all())]
        hubs = inside[inside["class"].isin(["railway_station", "stop_position"])
                      & inside.name.isin([h for h in cfg.loc[city].rail_hubs.split("|") if h])]
        hubs = hubs.drop_duplicates("name")

        fig = plt.figure(figsize=(13, 9), facecolor=PAPER)
        ax = fig.add_axes([0.01, 0.05, 0.68, 0.85])
        ax.set_facecolor(PAPER)
        if len(sea):
            sea.plot(ax=ax, color=SEA, linewidth=0, zorder=-1)
        b.plot(ax=ax, facecolor=LAND, edgecolor="none", zorder=0)
        for gdf, style in ((green, dict(color=GREEN, zorder=1)), (water, dict(color=WATER, zorder=2)),
                           (rivers, dict(color=WATER, lw=1.1, zorder=2))):
            if len(gdf):
                gdf.plot(ax=ax, linewidth=style.pop("lw", 0), **style)
        secondary = edges["class"] == "secondary"
        main = edges["class"].isin(MAJOR) & ~secondary
        edges[secondary].plot(ax=ax, color=ROAD, linewidth=0.5, zorder=3)
        edges[main].plot(ax=ax, color=ROAD_MAJOR, linewidth=0.9, zorder=4)
        if len(metro):
            metro.plot(ax=ax, color=METRO, linewidth=1.8, zorder=6)
        if len(stops):
            stops.plot(ax=ax, color=PAPER, edgecolor=METRO, markersize=9, linewidth=0.8, zorder=7)
        outline = b.boundary
        if "wards" in b["method"].iloc[0]:  # hide hairline gaps between wards (drawing only)
            outline = b.buffer(80).buffer(-80).boundary
        outline.plot(ax=ax, color=BORDER, linewidth=1.3, zorder=8)
        for c in hubs.geometry:
            ax.plot(c.x, c.y, "s", ms=8, color=INK, mec=PAPER, mew=1.5, zorder=9)

        x0, y0, x1, y1 = b.total_bounds
        pad = 0.04 * max(x1 - x0, y1 - y0)
        ax.set_xlim(x0 - pad, x1 + pad)
        ax.set_ylim(y0 - pad * 2, y1 + pad)
        air = airport(cfg.loc[city].airport_iata, infra)
        air_note = "none"
        if air is not None:
            p = air.to_crs(utm).centroid.iloc[0]
            code, away = cfg.loc[city].airport_iata, b.distance(p).iloc[0] / 1000
            air_note = f"{code}, " + ("inside boundary" if away == 0 else "at the city edge" if away < 1 else f"{away:.0f} km outside boundary")
            if away > 15 or away * 1000 > (x1 - x0):  # too far to show: point towards it from the edge
                centre = Point((x0 + x1) / 2, (y0 + y1) / 2)
                frame = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
                edge = LineString([centre, p]).intersection(frame.exterior)
                if edge.x > x1 - 1:  # room for the label to the right of the city
                    ax.set_xlim(x0 - pad, x1 + 0.22 * (x1 - x0))
                ax.annotate("", xytext=(edge.x, edge.y),
                            xy=(edge.x + (p.x - centre.x) / centre.distance(p) * pad * 0.9,
                                edge.y + (p.y - centre.y) / centre.distance(p) * pad * 0.9),
                            arrowprops=dict(arrowstyle="-|>", color=AIR, lw=2.5), zorder=10)
                ax.annotate(f"{code} airport\n{away:.0f} km beyond", (edge.x, edge.y), (0, -10),
                            textcoords="offset points", ha="left" if edge.x > x1 - 1 else "right", va="top", fontsize=9, color=INK, zorder=10)
            else:
                ax.set_xlim(min(x0, p.x) - pad, max(x1, p.x) + pad)
                ax.set_ylim(min(y0, p.y) - pad * 2, max(y1, p.y) + pad)
                ax.plot(p.x, p.y, "^", ms=13, color=AIR, mec=PAPER, mew=1.5, zorder=10)
                ax.annotate(code, (p.x, p.y), (9, 5), textcoords="offset points",
                            fontsize=10, fontweight="bold", color=INK, zorder=11,
                            path_effects=[withStroke(linewidth=3, foreground=PAPER)])
        ax.set_aspect("equal")
        ax.set_axis_off()

        km = 10 if x1 - x0 > 20_000 else 5  # scale bar
        sx, sy = ax.get_xlim()[0] + pad, ax.get_ylim()[0] + pad * 0.3
        ax.plot([sx, sx + km * 1000], [sy, sy], color=INK, lw=2.5, zorder=12)
        ax.text(sx + km * 500, sy + pad * 0.2, f"{km} km", ha="center", fontsize=9, color=INK, zorder=12)

        notes[city] = dict(airport=air_note, metro=bool(len(metro)))
        if web:
            if air is not None and x1 - pad < p.x < ax.get_xlim()[1]:  # keep the airport label inside the image
                ax.set_xlim(right=p.x + 3 * pad)
            wide, tall = np.ptp(ax.get_xlim()), np.ptp(ax.get_ylim())
            fig.set_size_inches(9 * min(1, wide / tall), 9 * min(1, tall / wide))
            ax.set_position([0, 0, 1, 1])
            fig.savefig(Path(web) / f"{slug(city)}.webp", dpi=220, transparent=True, pil_kwargs=dict(quality=86, method=6))
            plt.close(fig)
            continue

        fig.text(0.02, 0.945, city, fontsize=24, fontweight="bold", color=INK)
        fig.text(0.71, 0.86, "Indicators", fontsize=14, fontweight="bold", color=INK)
        weak = lambda name: " (low confidence)" if values.get(f"{name}_confidence") == "low" else ""
        yes_no = lambda v: "Yes" if int(v) == 1 else "No"
        card = [
            ("PM2.5, annual mean", shown(values, "pm25_ug_m3", lambda v: f"{v:.1f} µg/m³ ({monitors.get(city, '?')} monitors)"
                                         .replace("(1 monitors)", "(1 monitor)")
                                         .replace(")", ", low confidence)" if weak("pm25") else ")"))),
            ("Green cover (satellite)", shown(values, "green_cover_pct", lambda v: f"{v:.1f}%{weak('green_cover')}")),
            ("Road density", shown(values, "road_density_km_sqkm", lambda v: f"{v:.1f} km/km²{weak('road_density')}")),
            ("Metro operational", shown(values, "metro_operational", yes_no)),
            ("Airport operational", shown(values, "airport_operational", yes_no)),
            ("Living cost, one person, excl. rent", shown(values, "cost_of_living_index", lambda v: f"₹{v:,.0f} per month")),
            ("Mapped area", f"{b.area.iloc[0] / 1e6:,.0f} km²"),
            ("Airport location", air_note),
        ]
        for i, (label, text) in enumerate(card):
            y = 0.82 - i * 0.052
            fig.text(0.71, y, label, fontsize=9.5, color=MUTED)
            fig.text(0.71, y - 0.022, text, fontsize=12, color=INK)

        key = [Line2D([], [], color=INK, lw=1.3, label="12 km circle, not the official boundary"
                      if "FALLBACK" in b["method"].iloc[0] else "City boundary"),
               Patch(color=GREEN, label="Parks, forest, grass (OSM)"),
               Patch(color=WATER, label="Water"),
               Line2D([], [], color=ROAD_MAJOR, lw=1.4, label="Motorway, trunk, primary road"),
               Line2D([], [], color=ROAD, lw=1.4, label="Secondary road")]
        if len(metro):
            key.append(Line2D([], [], color=METRO, lw=2, marker="o", mfc=PAPER, ms=5, label="Metro line and station"))
        else:
            key.append(Line2D([], [], lw=0, label="No operational metro"))
        if len(hubs):
            key.append(Line2D([], [], lw=0, marker="s", color=INK, ms=7, label="Key railway station"))
        if air is not None:
            key.append(Line2D([], [], lw=0, marker="^", color=AIR, ms=9, label="Passenger airport"))
        fig.legend(handles=key, loc="lower left", bbox_to_anchor=(0.70, 0.06), frameon=False,
                   fontsize=10, labelcolor=INK)
        fig.text(0.02, 0.018, f"Boundary: {b['method'].iloc[0].replace('FALLBACK 12 km buffer', '12 km circle around the centre')}. Map data © OpenStreetMap contributors, via Overture Maps "
                 f"{overture.RELEASE}. "
                 "Mapped green areas are OSM features and will not match the satellite green cover figure.",
                 fontsize=8, color=MUTED)
        out = MAPS / f"{slug(city)}.png"
        fig.savefig(out, dpi=200, facecolor=PAPER)
        plt.close(fig)
        print(f"{city}: {out.relative_to(ROOT)} | metro segments {len(metro)}, stations {len(stops)}, "
              f"green {len(green)}, water {len(water)}, hubs {len(hubs)}, airport {air_note}")
    return notes


# -------------------------------------------------------------- Earth Engine
def gee(_):
    """Embed the shared boundaries in the script, so nothing has to be uploaded."""
    features = []
    for path in sorted(BOUNDARIES.glob("*.geojson")):
        g = gpd.read_file(path)
        utm = g.estimate_utm_crs()
        simple = g.to_crs(utm).simplify(30)
        drift = abs(simple.area.iloc[0] / g.to_crs(utm).area.iloc[0] - 1) * 100
        assert drift < 0.5, f"{path.stem}: simplifying changed the area by {drift:.2f}%"
        geom = json.loads(simple.to_crs(4326).to_json())["features"][0]["geometry"]
        geom["coordinates"] = json.loads(json.dumps(geom["coordinates"]),
                                         parse_float=lambda s: round(float(s), 5))
        features.append(f"  ee.Feature(ee.Geometry({json.dumps(geom, separators=(',', ':'))}, null, false), "
                        f"{{city: {json.dumps(g.city.iloc[0])}}})")
    template = (ROOT / "gee/green_cover_template.js").read_text(encoding="utf-8")
    out = ROOT / "gee/green_cover_analysis.js"
    out.write_text(template.replace("/*BOUNDARIES*/", ",\n".join(features)), encoding="utf-8")
    print(f"{out.relative_to(ROOT)}: {len(features)} cities, {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    steps = {"boundaries": boundaries, "roads": roads, "maps": maps, "gee": gee}
    if len(sys.argv) < 2 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    steps[sys.argv[1]](sys.argv[2:] or list(config().index))
