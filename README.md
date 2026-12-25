# Urban India 20

A data-driven comparison of livability, infrastructure, environmental quality and affordability across 20 Indian cities.

**Status:** Phase 2 of 6 complete (3-city pilot: Delhi, Bengaluru, Visakhapatnam).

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
| `metro_operational` | Infrastructure | 1 / 0 | Metro operators / MoHUA |
| `airport_operational` | Connectivity | 1 / 0 | AAI / DGCA |
| `cost_of_living_index` | Affordability | ₹ per month, one person, excluding rent | Numbeo (dated snapshot) |

Every collected value is logged with its URL, reference year and access date in `data/raw/source_log.csv`. Missing values stay missing.

## Pilot maps

![Delhi](visualisations/city_maps/delhi.png)
![Bengaluru](visualisations/city_maps/bengaluru.png)
![Visakhapatnam](visualisations/city_maps/visakhapatnam.png)

Map data © OpenStreetMap contributors (ODbL), via Overture Maps.

## Known limitations

- Visakhapatnam's PM2.5 comes from a single monitor, so it is a low-confidence value for the whole city.
- Boundaries are administrative. Delhi is the whole National Capital Territory, which includes rural land; the others are municipal areas.
- Visakhapatnam has no living cost value, because Numbeo published no estimate for it on 25 December 2026. It is left blank, not estimated.
- Living costs are crowd-sourced Numbeo estimates and leave out rent, which differs a lot between cities.
- Green cover counts trees, grass and shrub, not crops. With crops included, Delhi rises from 13.8% to 39.6%, because its boundary contains farmland.
- Road density depends on how completely volunteers have mapped each city in OpenStreetMap.

## Setup (Windows)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\verify_setup.py
```

No API key is required. If the optional OpenAQ API is used, copy `.env.example` to `.env` and add the key there.
