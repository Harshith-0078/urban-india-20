# Urban India 20

A data-driven comparison of livability, infrastructure, environmental quality and affordability across 20 Indian cities.

**Website:** https://harshith-0078.github.io/urban-india-20/ (click a city to see its map)

**Data as of 25-12-2026.** Each source covers its own period, listed in the [final report](reports/final_report.md).

**Status:** all parts are built. See the [Tableau dashboard](https://public.tableau.com/app/profile/antyakula.harshith/viz/urban-india-20/Dashboard1) and the [final report](reports/final_report.md). The dashboard steps are in [this guide](tableau/dashboard_guide.md).

The 20 cities are a purposive sample, not an official ranking or a representative sample of urban India.

| Group | Cities |
| :--- | :--- |
| Metropolitan (7) | Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Kolkata, Pune |
| Growth Hub (7) | Ahmedabad, Surat, Jaipur, Lucknow, Indore, Nagpur, Coimbatore |
| Regional Emerging (6) | Visakhapatnam, Bhubaneswar, Kochi, Vijayawada, Mysuru, Bhopal |

## Indicators

| Column | Dimension | Unit | Source |
| :--- | :--- | :--- | :--- |
| `pm25_ug_m3` | Environment | µg/m³, annual average | CPCB monitors via the OpenAQ archive, Mar 2025 to Feb 2026 |
| `green_cover_pct` | Environment | % of city area | Dynamic World V1 (Google Earth Engine) |
| `road_density_km_sqkm` | Infrastructure | km per km² | OpenStreetMap via Overture Maps 2026-12-16.0 |
| `metro_operational` | Infrastructure | 1 / 0 | PIB, PM India and news reports (see the source log) |
| `airport_operational` | Connectivity | 1 / 0 | Airports Authority of India, traffic report March 2026 |
| `cost_of_living_index` | Affordability | ₹ per month, one person, excluding rent | Numbeo (dated snapshot) |

Every collected value is logged with its URL, reference year and access date in `data/raw/source_log.csv`. Missing values stay missing.

The final table is [`urban_india_20_master.csv`](data/processed/urban_india_20_master.csv), explained in the [data dictionary](data/processed/data_dictionary.md) and built by `notebooks/02_data_cleaning.ipynb`.

## Charts and maps

All 10 charts are in [`visualisations/charts`](visualisations/charts), made by `notebooks/03_exploratory_analysis.ipynb`. All 20 city maps are in [`visualisations/city_maps`](visualisations/city_maps), made by `scripts/geo_pipeline.py maps`.

![All 20 cities on every indicator](visualisations/charts/10_city_comparison.png)
![Delhi](visualisations/city_maps/delhi.png)

Map data © OpenStreetMap contributors (ODbL), via Overture Maps. Pune and Ahmedabad boundaries: [Municipal Spatial Data](https://github.com/datameet/Municipal_Spatial_Data) by the DataMeet community (CC BY-SA 2.5 India), ward outlines joined together.

## Known limitations

- Kochi and Mysuru have no PM2.5 value. Kochi has no active monitor inside its boundary, and Mysuru's only monitor has too few valid days. Both are left blank.
- PM2.5 is low confidence where fewer than 3 monitors qualified: Surat (1); Indore (2); Coimbatore (1); Visakhapatnam (1); Bhubaneswar (2); Vijayawada (1).
- Monitors that repeat one exact value for 6 or more hours are treated as stuck, and those hours are removed. The published coordinates of two monitors (Mysuru, Indore) had a unit error and were corrected; see `coordinate_note` in `data/raw/cpcb_stations.csv`.
- Boundaries are administrative and come from different sources. Delhi is the whole National Capital Territory, which includes rural land. Surat had no open boundary, so a 12 km circle is used. Indore's covers only the older city (117 sq km), so its road density and green cover describe the core, not the current municipal area.
- Every city has an operating airport, so that column cannot separate the cities. `data/raw/airport_passengers.csv` holds passenger numbers as extra context.
- `metro_operational` says only whether a metro carries passengers, not how useful it is. Bhopal's counts as 1 with about 329 passengers a day.
- Visakhapatnam has no living cost value, because Numbeo published no estimate for it on 25 December 2026. It is left blank, not estimated.
- Living costs are crowd-sourced Numbeo estimates and leave out rent, which differs a lot between cities.
- Green cover counts trees, grass and shrub, not crops. With crops included, Delhi rises from 13.8% to 39.6%, because its boundary contains farmland. Surat rises from 12.2% to 41.5%.
- Each 10 m pixel gets one class, so trees between houses are often counted as built-up. This can understate green cover in leafy, low-rise cities; Kochi (5.9%) may be an example.
- Correlations use at most 20 hand-picked cities, so they show patterns here and not causes. The link between green cover and road density weakens from -0.49 to -0.36 without Delhi and Visakhapatnam.
- City maps draw only metro lines found to be open in December 2026. Some stations on Pune's Line 3 were still closed, and only the ones named in news reports are left out.
- Road density depends on how completely volunteers have mapped each city in OpenStreetMap.

## Future scope

This project is a dated snapshot. It does not update by itself when roads are extended, green cover is lost or new metro lines open. Possible next steps:

- **Yearly refresh:** repeat the data collection with newer dates and map releases, and check metro openings again by hand.
- **Change over time:** compare green cover, road density and PM2.5 across several years, using the same boundaries and method each year. For roads, new mapping in OpenStreetMap must be told apart from newly built roads.
- **Automatic updates:** run the scripts on a schedule and refresh the dashboard.

The detailed plan, with a backend, database and new features, is in [FUTURE_SCOPE.md](FUTURE_SCOPE.md).

## How to run it again

Run from the project folder, in this order:

| Step | Command or file | Result |
| :--- | :--- | :--- |
| 1. Collect | `notebooks/01_data_collection.ipynb` and `notebooks/green_cover_colab.ipynb` | `data/raw/` |
| 2. Clean | `notebooks/02_data_cleaning.ipynb` | `data/processed/` |
| 3. Analyse | `notebooks/03_exploratory_analysis.ipynb` | `visualisations/charts/` |
| 4. Maps | `scripts/geo_pipeline.py maps` | `visualisations/city_maps/` |
| 5. Dashboard file | `scripts/make_tableau_file.py` | `tableau/urban_india_20_tableau.csv` |
| 6. Website | `scripts/draw_landmarks.py`, `scripts/draw_icons.py`, then `scripts/build_website.py` | `docs/` |

The collected data is already saved, so steps 2, 3 and 5 work without step 1. Living cost and metro status were collected by hand.

## Setup (Windows)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\verify_setup.py
```

No API key is required. If the optional OpenAQ API is used, copy `.env.example` to `.env` and add the key there.
