# Data dictionary

For `urban_india_20_master.csv`: 20 rows, one per city. Blank cells are missing values. Links and notes for every value are in `data/raw/source_log.csv`.

| Column | Unit | Meaning | Filled (of 20) |
| :--- | :--- | :--- | ---: |
| `city` | text | City name | 20 |
| `state` | text | State or territory | 20 |
| `tier_group` | text | Metropolitan, Growth Hub or Regional Emerging. Chosen for this project, not an official class | 20 |
| `pm25_ug_m3` | µg/m³ | Annual mean PM2.5 from official monitors inside the city boundary, Mar 2025 to Feb 2026. Lower is better | 18 |
| `green_cover_pct` | % of classified area | Trees, grass and shrub in 2025, from satellite images. Crops are not counted | 20 |
| `road_density_km_sqkm` | km per sq km | Length of drivable public roads divided by city area | 20 |
| `metro_operational` | 1 or 0 | 1 = a metro carries passengers on the access date | 20 |
| `airport_operational` | 1 or 0 | 1 = an airport serving the city has scheduled passenger flights. 1 for every city | 20 |
| `cost_of_living_index` | ₹ per month | Numbeo estimate for one person, without rent. A rupee amount, not an index score | 19 |
| `airport_passengers_2025_26` | passengers | Domestic and international passengers, Apr 2025 to Mar 2026. Supporting column | 20 |
| `pm25_ref_year` | text | Year or period of `pm25_ug_m3` | 18 |
| `pm25_source` | text | Source of `pm25_ug_m3` | 18 |
| `pm25_confidence` | text | high, medium, low or no data, for `pm25_ug_m3` | 20 |
| `green_cover_ref_year` | text | Year or period of `green_cover_pct` | 20 |
| `green_cover_source` | text | Source of `green_cover_pct` | 20 |
| `green_cover_confidence` | text | high, medium, low or no data, for `green_cover_pct` | 20 |
| `road_density_ref_year` | text | Year or period of `road_density_km_sqkm` | 20 |
| `road_density_source` | text | Source of `road_density_km_sqkm` | 20 |
| `road_density_confidence` | text | high, medium, low or no data, for `road_density_km_sqkm` | 20 |
| `metro_ref_year` | text | Year or period of `metro_operational` | 20 |
| `metro_source` | text | Source of `metro_operational` | 20 |
| `metro_confidence` | text | high, medium, low or no data, for `metro_operational` | 20 |
| `airport_ref_year` | text | Year or period of `airport_operational` | 20 |
| `airport_source` | text | Source of `airport_operational` | 20 |
| `airport_confidence` | text | high, medium, low or no data, for `airport_operational` | 20 |
| `cost_of_living_ref_year` | text | Year or period of `cost_of_living_index` | 19 |
| `cost_of_living_source` | text | Source of `cost_of_living_index` | 19 |
| `cost_of_living_confidence` | text | high, medium, low or no data, for `cost_of_living_index` | 20 |
| `data_gaps` | text | Which value is blank and why, or none | 20 |
