# Urban India 20: Final report

**A data-driven comparison of livability, infrastructure, environmental quality and affordability across 20 Indian cities**

Data as of 25-12-2026. Interactive versions: [project website](https://harshith-0078.github.io/urban-india-20/) and [Tableau Public dashboard](https://public.tableau.com/app/profile/antyakula.harshith/viz/urban-india-20/Dashboard1).

## 1. Summary

This project compares 20 Indian cities on six indicators: PM2.5, green cover, road density, metro availability, airport availability and living cost. The main findings are:

- **Air is a problem in every measured city.** All 18 cities with data are above the WHO guideline for PM2.5 (5 µg/m³), and 11 are above India's limit (40 µg/m³). Delhi, at 98.7, is far above the rest.
- **Most of these cities have little green cover.** It is below 15% in 16 of the 20.
- **Metros follow city size.** All 7 metropolitan cities have one, against 5 of 7 growth hubs and 2 of 6 regional cities.
- **Living costs without rent are fairly close.** The costliest city, Mumbai, is 30% above the cheapest, Coimbatore.
- **No city is in the better half on all five measured indicators.**

The 20 cities were chosen by hand. They are not a ranking and do not represent all of urban India.

## 2. Question and cities

*How do 20 Indian cities differ in environment, infrastructure, connectivity and affordability, and do these go together?*

| Group | Cities |
| :--- | :--- |
| Metropolitan (7) | Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Kolkata, Pune |
| Growth Hub (7) | Ahmedabad, Surat, Jaipur, Lucknow, Indore, Nagpur, Coimbatore |
| Regional Emerging (6) | Visakhapatnam, Bhubaneswar, Kochi, Vijayawada, Mysuru, Bhopal |

The groups were made for this project and are not official classes.

## 3. Data and method

| Indicator | What it measures | Source | Period |
| :--- | :--- | :--- | :--- |
| PM2.5 (µg/m³) | Annual mean of official monitors inside the city | CPCB monitors via OpenAQ | Mar 2025 to Feb 2026 |
| Green cover (%) | Trees, grass and shrub as a share of city area | Dynamic World V1 satellite data | 2025 |
| Road density (km per sq km) | Drivable public roads divided by city area | OpenStreetMap via Overture Maps | 16 Dec 2026 |
| Metro (yes/no) | Is a metro carrying passengers? | PIB, PM India, news reports | Dec 2026 |
| Airport (yes/no, passengers) | Scheduled flights and passengers per year | Airports Authority of India | Apr 2025 to Mar 2026 |
| Living cost (₹ per month) | One person, without rent | Numbeo | 25 Dec 2026 |

- **Same boundary for each city.** One boundary file per city was used for roads, green cover, area and choosing air monitors.
- **PM2.5 rules.** A monitor counts only if at least 75% of its days are valid, and at least 50% in every quarter. Impossible readings, and sensors stuck on one value for 6 hours or more, are removed. Fewer than 3 monitors means low confidence.
- **Missing values stay blank.** 117 of 120 values were found. Nothing was estimated.
- **Extreme values are kept.** Unusual values were found with the 1.5 x IQR rule, checked and explained, not deleted.
- **Every value has a source.** The link, date and confidence level are in [`source_log.csv`](../data/raw/source_log.csv).

## 4. Findings

### 4.1 Air quality

![PM2.5](../visualisations/charts/01_pm25.png)

Delhi's yearly average (98.7 µg/m³) is about two and a half times India's limit. Even its cleanest monitor (75.0) is worse than the average of any other city. Lucknow is next at 56.9. Bengaluru is lowest at 26.4, which is still five times the WHO guideline. Several cities, from Hyderabad (38.7) to Surat (41.8), sit so close to the limit of 40 that being just above or below it means little.

### 4.2 Green cover

![Green cover](../visualisations/charts/02_green_cover.png)

Visakhapatnam (58.2%) and Mumbai (33.0%) stand out because large forests lie inside their boundaries, such as Sanjay Gandhi National Park in Mumbai. A high value does not mean that the streets where people live are green.

### 4.3 Roads

![Road density](../visualisations/charts/03_road_density.png)

Mysuru (22.1) and Indore (22.0) have the densest roads. Visakhapatnam is lowest (6.6), partly because much of its area is forested hills. Indore's boundary covers only the older city, so its value describes the core. Dense roads do not mean less traffic.

### 4.4 Metro and airports

![Metro](../visualisations/charts/04_metro.png)
![Airports](../visualisations/charts/05_airport.png)

14 of the 20 cities have a running metro. All 20 have an airport with scheduled flights, so passenger numbers are used to show the difference: from 78.7 million a year in Delhi to about 92,000 in Mysuru. The four busiest airports handle 64% of all passengers in this group.

### 4.5 Living cost

![Living cost](../visualisations/charts/06_cost_of_living.png)

Monthly cost for one person, without rent, runs from ₹29,648 in Coimbatore to ₹38,641 in Mumbai. Rent is left out and differs much more between cities, so real differences in affordability are larger than this chart shows.

### 4.6 Do the indicators go together?

![Correlation](../visualisations/charts/07_correlation.png)

Mostly not. Two pairs are the strongest:

- **Green cover and road density (-0.49):** greener cities have sparser roads. This drops to -0.36 without Delhi and Visakhapatnam, so it partly depends on extreme cities.
- **Living cost and airport passengers (+0.48):** cities with busier airports cost more. This stays about the same without those two cities (+0.46). Both may simply reflect city size.

Ten pairs were tested on 20 or fewer cities, so even these two should be read with care.

![PM2.5 and green cover](../visualisations/charts/08_pm25_vs_green.png)

Greener cities in this group do not have clearly cleaner air (+0.28, and +0.10 without Delhi and Visakhapatnam). This does not show that trees are useless against pollution. Location, weather and emissions also matter, and this project does not measure them.

![Cost and infrastructure](../visualisations/charts/09_cost_vs_infrastructure.png)

Costlier cities do not have denser roads (+0.08). A metro runs in 8 of the 9 costliest cities and in 6 of the other 10.

### 4.7 All cities together

![City comparison](../visualisations/charts/10_city_comparison.png)

Every city has a trade-off. Bengaluru has the lowest PM2.5 but the second-highest living cost. Delhi has the busiest airport and the worst air. No overall score was calculated, because the weight given to each indicator would be a personal choice.

Maps of all 20 cities are in [`visualisations/city_maps`](../visualisations/city_maps).

## 5. Limitations

- **Small, chosen sample.** The results describe these 20 cities only, and show patterns, not causes.
- **Missing data.** Kochi and Mysuru have no PM2.5 value, and Visakhapatnam has no living cost.
- **Low-confidence PM2.5.** Surat, Coimbatore, Visakhapatnam and Vijayawada rely on 1 monitor each, and Indore and Bhubaneswar on 2.
- **Boundaries differ.** Delhi includes rural land, Surat uses a 12 km circle because no open boundary was found, and Indore covers only the older city. This affects green cover and road density.
- **Green cover leaves out crops.** With crops counted, Delhi would rise from 13.8% to 39.6%. Trees between houses are often counted as buildings.
- **Volunteer and crowd-sourced data.** Road density depends on how fully each city is mapped in OpenStreetMap, and living cost on prices sent in by Numbeo users.
- **Metro is only yes or no.** It does not show how long or how well used the network is. Bhopal counts the same as Delhi.
- **Different time periods.** The indicators cover slightly different dates between 2025 and 2026.

## 6. Conclusion

These 20 cities differ most in air quality, green cover and airport traffic, and least in living cost without rent. Doing well on one indicator says little about the others. A single "best city" label would hide this, so the cities are better compared one indicator at a time.

## 7. Future scope

This is a dated snapshot and does not update by itself. Next steps could be a yearly refresh, tracking change over several years (for example green cover loss), adding rent, and scheduled updates of the dashboard.

## 8. Sources and tools

- PM2.5: Central Pollution Control Board monitors, through the [OpenAQ archive](https://openaq-data-archive.s3.amazonaws.com)
- Green cover: [Dynamic World V1](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1), Google and World Resources Institute (CC BY 4.0)
- Roads and maps: © OpenStreetMap contributors (ODbL), through [Overture Maps](https://overturemaps.org)
- Pune and Ahmedabad boundaries: [DataMeet](https://github.com/datameet/Municipal_Spatial_Data) (CC BY-SA 2.5 India)
- Airports: [Airports Authority of India, March 2026 traffic report](https://www.aai.aero/sites/default/files/traffic-news/Mar2k26Annex3_0.pdf)
- Metro: [PIB metro network backgrounder, March 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/mar/doc2026315824501.pdf), with later openings listed in the source log
- Living cost: [Numbeo](https://www.numbeo.com/cost-of-living/)

Tools: Python (pandas, GeoPandas, Matplotlib), Google Earth Engine, Google Colab, Tableau Public.
