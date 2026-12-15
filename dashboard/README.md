# GridWise India – Interactive HTML Executive Dashboard

A modern, high-performance, single-page browser-based executive analytics cockpit for India's national electricity grid.

Built with **HTML5, CSS3, JavaScript, and Apache ECharts**, this dashboard presents verified official statistics from the **Central Electricity Authority (CEA)**, **NITI Aayog (ICED)**, and **POSOCO (GRID-INDIA)**.

---

## 1. Key Architectural Features

- **Strict One-Screen Viewport Layout (100vh):** Specifically engineered to display all headers, 4 KPI cards, 3 interactive filter dropdowns, 6 analytical visualizations, and an executive insights ticker simultaneously within **1920 × 1080 resolution** with **zero vertical scrolling**.
- **100% Offline Capable & Zero CORS Friction:** Bundles a local copy of Apache ECharts (`js/echarts.min.js`) and loads data natively via `data/gridwise_data.js` with fallback to `data/gridwise_data.json`. Opens instantly via `file:///` double-click or any HTTP web server.
- **Dynamic Multi-Dimensional Slicing:** Responsive client-side filtering across:
  - **Financial Year:** `All Financial Years (FY20–FY24)`, `FY 2019-20`, `FY 2020-21`, `FY 2021-22`, `FY 2022-23`, `FY 2023-24`.
  - **State / Union Territory:** Alphabetical dropdown of 33 standardized jurisdictions.
  - **Fuel Source:** `All Fuel Sources`, `Thermal`, `Hydro`, `Nuclear`, `Renewable Energy (RES)`.
- **Live KPI Recalculation:** Dynamically re-aggregates gross generation, clean power share, capacity figures, and state rankings in real time.
- **Client-Side CSV Data Export:** One-click download of filtered slices directly from the browser.

---

## 2. Analytical Visualizations

| Visual | Chart Type | Data Source & Analytical Scope |
| :--- | :--- | :--- |
| **Chart 1: Monthly Generation Trends** | Smooth Stacked Area / Line | 60 months of monthly gross generation (Thermal, RES, Hydro, Nuclear) tracking seasonal peaks and summer monsoon transitions. |
| **Chart 2: Fuel-Wise Generation Mix** | Interactive Donut | Granular fuel breakdown: Coal (75.2%), RES Solar & Wind (13.1%), Large Hydro (9.1%), Nuclear (2.6%), Gas, and Diesel. |
| **Chart 3: Installed Capacity Trajectory** | Stacked Column Bar | FY19 to FY24 capacity expansion from 356.1 GW to 441.97 GW, highlighting clean energy momentum. |
| **Chart 4: Top Consuming States** | Ranked Horizontal Bar | Benchmark consumption across top 10 states led by Maharashtra (422.3 MU/d), Gujarat (328.7 MU/d), and Tamil Nadu (298.5 MU/d). |
| **Chart 5: Supply-Demand Deficit Gap** | Ranked Horizontal Bar | Requirement vs Availability deficit percentages, highlighting structural grid reliability (national deficit reduced to 0.3%). |
| **Chart 6: Actual Demand vs ML Forecast** | Time-Series Line with 95% CI | Out-of-sample chronological test set evaluation comparing Actual Demand against Random Forest (MAPE: 3.40%), Ridge (MAPE: 3.47%), and Naive baselines. |

---

## 3. Directory Structure

```text
dashboard/
├── index.html                      # Single-page executive cockpit
├── css/
│   └── style.css                   # Responsive 100vh CSS grid layout & executive palette
├── js/
│   ├── echarts.min.js              # Bundled Apache ECharts 5.5.0 library (offline)
│   ├── charts.js                   # Chart rendering, options, themes, and tooltips
│   ├── filters.js                  # State management, KPI recalculations, and CSV export
│   └── dashboard.js                # Main bootstrapping and lifecycle controller
├── data/
│   ├── gridwise_data.js            # Standalone JS dataset for zero-CORS file:// execution
│   └── gridwise_data.json          # Machine-readable JSON data model
├── GridWise_Dashboard_Preview.png  # 1920x1080 high-resolution visual capture
└── README.md                       # Dashboard documentation
```

---

## 4. Execution Instructions

### Option A: Direct Browser Launch (Recommended)
Open [`dashboard/index.html`](index.html) directly in any browser (for example, by double-clicking it from your local repository clone) — all assets and datasets load locally without CORS restrictions.

### Option B: Local Python HTTP Server
Run from the project root:
```powershell
python -m http.server 8000
```
Then navigate to:
```text
http://localhost:8000/dashboard/
```

---

## 5. Automated Verification Status

The HTML dashboard is verified by the automated test suite in [`tests/test_dashboard.py`](../tests/test_dashboard.py) with 100% test pass:
- **File Asset Integrity:** All HTML, CSS, JS, and JSON assets verified.
- **Data Model Accuracy:** 1,739.09 BU generation, 441.97 GW capacity, 33 states, 97 forecast points verified against CEA/POSOCO sources.
- **Headless Edge Browser Execution:** Zero severe console errors and 0px vertical overflow validated at 1920×1080 resolution.
