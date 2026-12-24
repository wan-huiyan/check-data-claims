# Endpoint notes

From a fact-check in April 2026. Rows marked **checked 2026-12-23** were run again
with `scripts/check_sources.py`; the rest were not. Addresses change: check before
you rely on one.

Training knowledge about data source **existence** is usually correct —
institutions like ONS, FRED, BoE are stable. But training knowledge about
**URL paths and API endpoints** decays fast. The fact-check found:

### Known-Unstable Endpoints (verify every time)

| Provider | What changes | Pattern |
|---|---|---|
| **ONS** | API endpoints retire without redirect. The Beta API (`api.beta.ons.gov.uk/v1/timeseries/{cdid}/data`) was retired Nov 2024 with no successor at the same path (404, checked 2026-12-23). | Always verify the current API. The ONS *website* JSON endpoint (`www.ons.gov.uk/{topic_path}/timeseries/{cdid}/{dataset}/data`) has been stable longer but requires knowing the full topic path per CDID (checked 2026-12-23). |
| **FRED** | OECD-sourced series IDs get retired when OECD restructures data. 3 of 8 UK series IDs from training knowledge were dead. | Always `curl` the FRED series page before including it. Replacement series often exist with different IDs covering the same concept. |
| **Nationwide** | URL paths change (e.g., `/about/house-price-index` → `/house-price-index`, checked 2026-12-23). | Check the main page URL. Data download paths also shift. |

### Known-Stable Endpoints (high confidence, still verify)

| Provider | Endpoint | Notes |
|---|---|---|
| **Open-Meteo** | `archive-api.open-meteo.com/v1/archive` | Field names stable. API accepts variant spellings (e.g., both `windgusts_10m_max` and `wind_gusts_10m_max`, checked 2026-12-23). |
| **GOV.UK** | `gov.uk/bank-holidays.json` | Unchanged for years. Structure: `england-and-wales.events[]` (checked 2026-12-23). |
| **FRED** (core series) | `api.stlouisfed.org/fred/series/observations` | Core US series are rock-solid. UK/OECD-sourced series are the fragile ones. |
| **DESNZ Fuel** | `gov.uk/government/statistics/weekly-road-fuel-prices` | The older `statistical-data-sets/oil-and-petroleum-products-weekly-statistics` address redirects here (checked 2026-12-23). |
| **yfinance** | `yf.download("^FTMC")` | Yahoo Finance tickers are stable for major indices. |

### Systematic Anti-Patterns Discovered

1. **OECD-sourced FRED series are fragile.** FRED republishes OECD data, and
   when OECD restructures (which happens every few years), the FRED series IDs
   break. Always verify UK/international FRED series — US-domestic ones are safe.

2. **Training knowledge fabricates plausible-but-wrong series IDs.** Example:
   `EAFP` was listed as an ONS CDID but we found no such series (nothing at its retail sales address, 404, checked 2026-12-23). The alphabetical
   sequence goes EAFS, EAFT, EAFU, EAFV, EAFW — no EAFP. The ID *looked*
   plausible but was hallucinated. Always verify series IDs against the
   provider's own catalog, not just check if the concept exists.

3. **Training knowledge can mislabel series.** `GBRPRCNTO01IXOBSAM` was
   labelled "PPI Non-Food". Its OECD code `PRCNTO01` points to construction
   production, but FRED did not answer when we checked on 2026-12-23, so the
   title is unconfirmed. Always check the actual title returned by the API, not just the series ID.

4. **Government data sources get discontinued.** The BoE CHAPS card spending
   series was active in training data but permanently discontinued April 2025.
   For any government/central bank data source, check whether it's still being
   updated — look for the latest data point date, not just whether the page loads.

5. **API retirement != data disappearance.** When ONS retired its Beta API,
   the data remained accessible via the website JSON endpoint at different URLs.
   If an API returns 404, search for the data through the provider's main site
   before concluding the data is gone.

6. **Licensed platforms rarely have public field schemas.** Pathmatics/Sensor
   Tower's API docs and data dictionaries are entirely gated behind their
   customer portal (`help.sensortower.com`). When documenting a licensed
   source, use this escalation ladder:
   1. Search for public API/developer docs (often gated — confirm this)
   2. Check public blog posts and product pages for metrics & dimensions
   3. Look for third-party integrations (R/Python packages, MCP servers,
      Domo/Fivetran connectors) that may expose partial schemas
   4. State clearly what IS known (metrics, dimensions, export formats)
      vs what ISN'T (exact column names) — don't invent field names
   5. Provide an actionable next step: "do a CSV export to see headers"
      or "check the customer help centre at [URL]"

   This applies broadly: SimilarWeb, Comscore, Nielsen, Kantar, and most
   commercial data platforms gate their schemas. The report should document
   what's publicly verifiable and flag the rest as "verify with platform access."
