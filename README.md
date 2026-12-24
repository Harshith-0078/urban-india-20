# Urban India 20

A data-driven comparison of livability, infrastructure, environmental quality and affordability across 20 Indian cities.

**Status:** Phase 1 of 6 (setup). No indicator values have been collected yet.

The 20 cities are a purposive sample, not an official ranking or a representative sample of urban India.

| Group | Cities |
| :--- | :--- |
| Metropolitan (7) | Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Kolkata, Pune |
| Growth Hub (7) | Ahmedabad, Surat, Jaipur, Lucknow, Indore, Nagpur, Coimbatore |
| Regional Emerging (6) | Visakhapatnam, Bhubaneswar, Kochi, Vijayawada, Mysuru, Bhopal |

## Indicators

| Column | Dimension | Unit | Planned source |
| :--- | :--- | :--- | :--- |
| `pm25_ug_m3` | Environment | µg/m³, annual average | CPCB / OpenAQ / IQAir |
| `green_cover_pct` | Environment | % of city area | Dynamic World V1 (Google Earth Engine) |
| `road_density_km_sqkm` | Infrastructure | km per km² | OpenStreetMap via OSMnx |
| `metro_operational` | Infrastructure | 1 / 0 | Metro operators / MoHUA |
| `airport_operational` | Connectivity | 1 / 0 | AAI / DGCA |
| `cost_of_living_index` | Affordability | Index | Numbeo (dated snapshot) |

Every collected value is logged with its URL, reference year and access date in `data/raw/source_log.csv`. Missing values stay missing.

## Setup (Windows)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\verify_setup.py
```

No API key is required. If the optional OpenAQ API is used, copy `.env.example` to `.env` and add the key there.
