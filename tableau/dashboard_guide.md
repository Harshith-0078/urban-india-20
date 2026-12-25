# Build the Tableau Public dashboard

One dashboard with a map, a chart comparing the cities and a scatter plot. Data file: `tableau/urban_india_20_tableau.csv`.

Published dashboard: https://public.tableau.com/app/profile/antyakula.harshith/viz/urban-india-20/Dashboard1

Menu names can differ slightly between Tableau versions. It can also be built in the browser: on public.tableau.com choose **Create > Web Authoring**, upload the data file and start at section 2. There is no Save As there; use **Publish**.

## 1. Install and connect

1. Go to [public.tableau.com](https://public.tableau.com), sign up (free) and download **Tableau Desktop Public Edition**. Do not take "Free Edition": it cannot publish to Tableau Public.
2. Open it. Under **Connect**, click **Text file** and choose `urban_india_20_tableau.csv`.
3. Check the preview: 20 rows, and Delhi's PM25 is 98.7. Kochi and Mysuru have no PM25, and Visakhapatnam has no Living cost. These are real gaps, so leave them.
4. Click **Sheet 1** at the bottom.

## 2. Sheet "City map"

1. Double-click the Sheet 1 tab and rename it `City map`.
2. Drag **Longitude** to **Columns** and **Latitude** to **Rows**. Use the ones **without** "(generated)" after the name.
3. Drag **City** to **Detail** on the Marks card. You should see 20 points.
4. Change the Marks drop-down from Automatic to **Circle**.
5. Drag **Metro running** to **Color**, and **Airport passengers** to **Size**.
6. Drag these to **Tooltip**, one at a time: **State, Group, About PM25, About green cover, About roads, About living cost, About airport**.
7. Hover over Surat. You should see "41.8 µg/m³ (1 monitor, low confidence)".

## 3. Sheet "Compare cities"

1. Click the new worksheet icon at the bottom. Rename the sheet `Compare cities`.
2. Drag **City** to **Rows**.
3. Drag these to **Columns**, side by side: **PM25, Green cover, Road density, Living cost**. You get four sets of bars.
4. On the Marks card named **All**, drag **Group** to **Color**, and the same five **About** fields to **Tooltip**.
5. On the Marks card named **SUM(PM25)**, drag **PM25** to **Label**. Use this card, not **All**, or every bar shows four numbers. Do the same on the other three cards with their own field.
6. Double-click each axis at the bottom and change its title:
   - `PM2.5 (µg/m³), lower is better`
   - `Green cover (% of city)`
   - `Road density (km per sq km)`
   - `Living cost without rent (₹ per month)`
7. Hover over the PM2.5 axis and click the small sort icon to sort the cities.

## 4. Sheet "Green cover and PM2.5"

1. Add a new worksheet and rename it `Green cover and PM2.5`.
2. Drag **Green cover** to **Columns** and **PM25** to **Rows**.
3. Drag **City** to **Detail** and also to **Label**. Drag **Group** to **Color**.
4. Change Marks to **Circle**, and add the **About** fields to **Tooltip**.
5. A small "2 nulls" note appears at the bottom right (Kochi and Mysuru). Right-click it and choose **Hide Indicator**. The source note on the dashboard names them instead.
6. Set the axis titles to `Green cover (% of city)` and `PM2.5 (µg/m³)`.

## 5. Filters

1. Go to the `Compare cities` sheet. Drag **Group** to **Filters**, click **All**, then **OK**.
2. Right-click **Group** on the Filters shelf and choose **Show Filter**.
3. Right-click it again: **Apply to Worksheets > All Using This Data Source**.
4. Do steps 1 to 3 again with **Metro running**.

## 6. The dashboard

1. Click the new dashboard icon at the bottom. Rename it `Urban India 20`.
2. On the left, under **Size**, choose **Fixed size** and set 1200 x 1000.
3. Drag the sheets in like this:

   | Left | Right |
   | :--- | :--- |
   | City map (top) | Compare cities (full height) |
   | Green cover and PM2.5 (bottom) | |

   To show all 20 cities without scrolling, click Compare cities, open its small arrow menu and choose **Fit > Entire View**.

4. Tick **Show dashboard title** and set it to `Urban India 20: how 20 Indian cities compare`.
5. Click the map, then the small funnel icon (**Use as Filter**). Clicking a city now filters the other charts. Click empty map space to reset.
6. Drag a **Text** object to the bottom and paste this:

   > 20 chosen cities, not an official ranking. No data: PM2.5 for Kochi and Mysuru; living cost for Visakhapatnam. Low-confidence values are marked in the tooltips. On the map, circle size shows airport passengers. Sources: CPCB monitors via OpenAQ (Mar 2025 to Feb 2026); Dynamic World V1 (2025); © OpenStreetMap contributors via Overture Maps (16 Dec 2026); Airports Authority of India (2025-26); PIB, PM India and news reports for metro status (Dec 2026); Numbeo (25 Dec 2026).

## 7. Check, save and publish

1. Try both filters and click a few cities. Compare Delhi with this: PM2.5 98.7, green cover 13.8, road density 13.6, living cost ₹34,493.
2. **File > Save As**: save as `urban_india_20.twbx` in the project's `tableau` folder.
3. **File > Save to Tableau Public** (in some versions: **Server > Tableau Public > Save to Tableau Public**). Sign in and name it `Urban India 20`. If it asks for an extract, click the **Data Source** tab, choose **Extract**, and try again.
4. Your browser opens the published dashboard. Copy its link.

Anything published is public, and your Tableau profile name is visible.
