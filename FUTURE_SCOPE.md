# Future Scope & Roadmap — Urban India 20

> **Current Status (v1.0 — Static Release):** Live on GitHub Pages as a reproducible, dated snapshot (`25-12-2026`) covering 20 purposively selected Indian cities across 4 dimensions and 6 primary indicators, with layered city maps and an embedded Tableau Public dashboard.
>
> **Purpose of this document:** Outline high-value Phase 2 enhancements that evolve **Urban India 20** from a static EDA project into a dynamic, end-to-end **data engineering + full-stack** platform without altering the frozen v1.0 snapshot.

---

## 1. Quick Polish (v1.1 — Before Final Submission)
Small, zero-backend improvements for the current static GitHub Pages site:
- **Headline findings on Home:** Add 2–3 sharp takeaways at the top of the landing page (e.g., how PM2.5 compares against India's 40 µg/m³ limit, and whether green cover aligns with air quality across the sample).
- **Inline data-confidence flags:** Display `*` (fewer than 3 CPCB monitors) and boundary caveats (Delhi whole territory, Surat 12 km circle, Indore older city) directly next to affected cities in the `Compare` view.
- **Fresh-session QA:** Verify embedded Tableau Public view and external links (`Read the full report`, `See the code and sources`, `Open the full table`) in an incognito browser window.
- **Header spacing:** Add a subtle divider or extra padding between the brand title and `"Data as of 25-12-2026"`.

---

## 2. Backend API Layer (Phase 2 — FastAPI)
Introduce a lightweight Python backend using **FastAPI** (auto-generating interactive docs at `/docs`) so the site supports dynamic computation and keeps API keys secure.

### Proposed Free-Tier Architecture
| Layer | Tool / Technology | Role | Hosting |
| :--- | :--- | :--- | :--- |
| **Frontend** | Existing HTML/CSS/JS site | Calls API via `fetch()` instead of reading static CSV/JSON | **GitHub Pages** (keep as-is) |
| **Backend API** | **Python + FastAPI** | Serves city data, computes custom scores, hides API keys | **Render** or **Railway** (free tier) |
| **Database** | **PostgreSQL** (+ optional **PostGIS**) | Stores metrics, time-series snapshots, sources, and user feedback | **Supabase** (free tier) |
| **Auto-updater** | **GitHub Actions** (scheduled cron) | Periodically fetches fresh data and writes new snapshots | **GitHub** (free) |

### Minimal v1 API Endpoints
| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/cities?tier=Metropolitan&metro=1&sort=pm25_ug_m3` | Filter, sort, and paginate city records |
| `GET` | `/api/cities/{slug}` | Full profile, metadata, boundary notes, and source caveats for one city |
| `GET` | `/api/compare?cities=delhi,bengaluru,visakhapatnam` | Side-by-side metric comparison and computed deltas |
| `POST` | `/api/score` | Accepts custom user weights and returns live normalized city scores |
| `GET` | `/api/cities/{slug}/history?metric=pm25` | Time-series trend once periodic snapshots are collected |
| `POST` | `/api/feedback` | Saves visitor-submitted corrections or outdated-data flags to PostgreSQL |

---

## 3. Database & Time-Series Storage
Replace the flat 20-row CSV with a relational schema in **PostgreSQL (Supabase)** so historical snapshots can be preserved rather than overwritten:
- `cities` — city slug, name, state, tier group, boundary type, and caveat notes.
- `metrics_snapshots` — city ID, indicator, numeric value, unit, confidence flag, and `snapshot_date`.
- `sources` — source name, URL, license, and reference period for every indicator.
- `feedback` — user-submitted corrections, metro/airport updates, and moderation status.
- *(Optional)* Enable **PostGIS** to store city polygons and run server-side spatial queries.

---

## 4. Automated Data Refresh (No Exposed Secrets)
- **Scheduled GitHub Actions workflow:** Run a monthly or quarterly Python ingestion script via cron to fetch updated public metrics (e.g., **OpenAQ** PM2.5 averages), validate values, and insert a new row in `metrics_snapshots`.
- **Secrets management:** Store API keys safely in **GitHub Secrets** (for Actions) and the **Render/Railway environment variable dashboard** (for FastAPI)—never in frontend JavaScript or committed code.
- **Alternative low-effort option:** For a 100% static setup, GitHub Actions can periodically refresh the JSON/CSV directly in the repo and auto-commit it, keeping the site zero-backend while still updating automatically.

---

## 5. Interactive & User-Facing Features
Features made possible once the backend and database are live:
- **Custom Weighted Scoring:** Sliders allowing visitors to weight air quality, green cover, road density, metro, airport, and affordability to generate personalized, transparent rankings.
- **Shareable Comparison Links:** URL-encoded comparison views (e.g., `?compare=delhi,pune,kochi`) so users can bookmark and share specific comparisons.
- **Crowdsourced Data Updates:** Simple form for visitors to flag new metro extensions, updated airport stats, or boundary corrections (queued in `feedback` for manual review before publishing).
- **Trend Views:** Line charts comparing seasonal or year-over-year PM2.5 and cost-of-living shifts once multiple snapshots exist.

---

## 6. Scaling Beyond 20 Cities
- Expand the dataset incrementally from **20 → 30–50+ cities** once data coverage (especially **CPCB** station counts and **Numbeo** sample sizes) is verified for each added city.
- Standardize open administrative boundary polygons to remove fallback circle approximations where possible.
- Pair expansion with server-side pagination, search, and filtering so frontend performance stays fast on all devices.

---

## 7. Implementation Order (When Resuming)
1. Freeze `v1.0` static snapshot and tag the release on GitHub (`git tag v1.0`).
2. Add a `backend/` folder with a minimal FastAPI app (`main.py`) reading the existing `urban_india_20_master.csv` into endpoints 1–4.
3. Configure CORS in FastAPI to allow requests from `https://harshith-0078.github.io`.
4. Migrate CSV data into Supabase (PostgreSQL) and wire up `POST /api/feedback` + `metrics_snapshots`.
5. Deploy the backend to Render/Railway and point the GitHub Pages frontend's `fetch()` calls to the live API URL.
6. Set up the scheduled GitHub Action for automated periodic data refreshes.

---

*Note: All future extensions must preserve v1.0 data integrity principles—never fabricate values, document every source and reference period, and keep missing or low-confidence indicators transparently flagged.*
