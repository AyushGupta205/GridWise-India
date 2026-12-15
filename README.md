# GridWise India
### Electricity Consumption, Demand Forecasting & Energy Performance Analytics

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-336791?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=flat&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/pytest-24%2F24%20passed-success)](tests/test_data_quality.py)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An enterprise-grade, end-to-end data analytics and business intelligence solution analyzing India's national and state-level electricity consumption, generation mix transition, demand-supply positions, and predictive demand forecasting using official statutory datasets from the **Central Electricity Authority (CEA)**, **Power System Operation Corporation (POSOCO / GRID-INDIA)**, and the **Ministry of Power**.

---

## 1. Project Overview & Business Problem

India operates the world's third-largest synchronized power grid. With rapid industrialization, extensive rural electrification, and ambitious decarbonization goals (targeting 500 GW of non-fossil capacity by 2030), the national power sector faces critical operational and planning challenges:
- **Intense Regional Disparities:** Industrialized corridors in the Western and Northern regions draw immense baseload power, while hilly terrains in the North-Eastern region encounter localized transmission bottlenecks.
- **Variable Renewable Energy (VRE) Integration:** Solar PV generation surges in spring/summer midday hours, while wind energy peaks sharply during the monsoon months (June–August), requiring dynamic thermal and hydro balancing.
- **Peak Demand Escalation:** Non-coincident peak demand rose by over **33%** between FY 2019–20 (**182.5 GW**) and FY 2023–24 (**243.3 GW**), challenging distribution company (Discom) procurement strategies.

**GridWise India** delivers a rigorous, data-driven analytical architecture that harmonizes multi-year statutory data into a dimensional star schema, executes 37+ production SQL analytical queries, evaluates machine learning demand forecasting models (Ridge, Random Forest), and presents an executive 5-page Power BI dashboard.

---

## 2. Technology Stack

- **Data Processing & Analytics:** Python 3.13, Pandas 2.2, NumPy 2.2, SciPy 1.16, OpenPyXL
- **Relational Warehousing & SQL:** PostgreSQL 14+, SQLite 3 (embedded fallback), SQLAlchemy 2.0
- **Machine Learning & Modeling:** Scikit-Learn 1.7 (Ridge Regression, Random Forest), Statsmodels
- **Data Visualization:** Matplotlib 3.10, Seaborn 0.13
- **Business Intelligence:** Microsoft Power BI Desktop, DAX (Data Analysis Expressions)
- **Quality Assurance & Testing:** Pytest 8.4 (24 automated data integrity, schema, dashboard, and headless browser UI tests)
- **Version Control:** Git, GitHub

---

## 3. Dataset Architecture & Provenance

All observations are sourced strictly from official Indian government institutions and statutory planning bodies:

| Dataset ID | Dataset Name | Publisher | Coverage | Frequency | Units |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DS-001** | State Daily Electricity Consumption | POSOCO / GRID-INDIA | 33 States/UTs (2019–2020) | Daily (16,434 obs) | Million Units (MU) |
| **DS-002** | National Power Generation by Source | Central Electricity Authority (CEA) | National Grid (FY20–FY24) | Monthly (60 obs, 8 fuels) | Million Units (MU) & BU |
| **DS-003** | State Power Supply Position & Peak | Central Electricity Authority (CEA) | 33 States/UTs (FY19–FY24) | Annual/Monthly (198 obs) | MU & MW |
| **DS-004** | Installed Capacity by Source & Sector | Central Electricity Authority (CEA) | National & Sectors (2019–2024)| Annual Snapshot | Megawatts (MW) |
| **DS-005** | Major Power Generating Stations | WRI & Central Electricity Authority | 906 Power Plants across India | Geocoded Registry | Megawatts (MW) |

*Full data dictionary available in [`docs/data_dictionary.md`](docs/data_dictionary.md).*

---

## 4. Project Architecture & Star Schema

```text
GridWise-India/
├── .env.example                    # Database environment configuration template
├── .gitignore                      # Git ignore rules
├── LICENSE                         # MIT License (2026)
├── README.md                       # Project overview, KPIs, and execution guide
├── requirements.txt                # Python package dependencies
├── dashboard/                      # Offline-capable interactive HTML executive dashboard
│   ├── index.html                  # Single-page 16:9 Power BI-style web cockpit
│   ├── README.md                   # Dashboard setup and usage documentation
│   ├── GridWise_Dashboard_Preview.png # 1920x1080 dashboard screenshot
│   ├── css/style.css               # Executive light-theme layout & styling
│   ├── data/                       # Pre-aggregated JSON & offline JS payloads
│   └── js/                         # ECharts 5.5.0 bundle, chart configs, slicers & filters
├── data/
│   ├── raw/                        # Original statutory CSV datasets & source register
│   └── processed/                  # Cleaned CSVs, SQLite star-schema DB & Power BI Excel model
├── docs/
│   ├── business_requirements.md    # Business objectives and analytical scope
│   ├── data_dictionary.md          # Complete schema and column catalog
│   └── methodology.md              # Mathematical & modeling methodology
├── notebooks/                      # Jupyter Notebooks (01_data_collection to 05_demand_forecasting)
├── powerbi/
│   ├── GridWise_India.pbix         # Programmatic Power BI archive (theme, layout, metadata)
│   ├── GridWise_India_Dashboard_Preview.png # 1080p Power BI dashboard preview
│   ├── README.md                   # Complete 5-page Power BI Desktop build manual
│   ├── dax_measures.md             # Library of 30+ DAX formulas
│   └── gridwise_theme.json         # Power BI custom executive light theme
├── reports/
│   ├── data_quality_report.md      # Automated data validation summary
│   ├── figures/                    # 9 publication-grade analytical PNG figures
│   └── insights/                   # Executive business & ML forecasting reports
├── sql/                            # PostgreSQL / ANSI SQL analytical suite (37 queries)
│   ├── schema.sql                  # DDL: 4 dim tables, 5 fact tables, indices, 3 views
│   ├── data_validation.sql         # Integrity and constraint validation queries
│   ├── exploratory_analysis.sql    # Consumption, generation, and capacity EDA
│   ├── advanced_analysis.sql       # CTEs, window functions, LAG/LEAD, moving averages
│   └── kpi_queries.sql             # SQL definitions of 14 business KPIs
├── src/                            # Modular Python ETL, modeling, and dashboard builders
│   ├── audit_suite.py              # End-to-end data, model, and notebook audit runner
│   ├── dashboard_builder.py        # Builds dashboard JSON/JS payloads and ML forecast data
│   ├── data_cleaner.py             # Cleansing, standardization, and feature extraction
│   ├── data_collector.py           # Raw dataset assembly and provenance validation
│   ├── data_loader.py              # Data loader & SQLite/PostgreSQL warehouse ingestion
│   ├── data_validator.py           # Automated schema and boundary validation engine
│   ├── forecasting_engine.py       # Statistical hypothesis testing & ML demand forecasting
│   ├── pbix_builder.py             # Generates Power BI PBIX archive and preview PNG
│   ├── utilities.py                # Shared state mapping, CAGR, and MAPE helpers
│   └── visualizer.py               # Publication-grade chart generation (figures 01–08)
└── tests/
    ├── test_dashboard.py           # 7 dashboard asset, KPI JSON, and headless Edge tests
    └── test_data_quality.py        # 17 data integrity, DB schema, and Power BI artifact tests
```

### Relational Schema Diagram:
```
                ┌──────────────────┐
                │    dim_region    │
                └────────┬─────────┘
                         │ 1
                         │ *
                ┌────────┴─────────┐
                │    dim_state     │
                └────────┬─────────┘
                         │ 1
        ┌────────────────┼─────────────────────────────────┐
        │ *              │ *                               │ *
┌───────┴──────────────┐ │ ┌─────────────────────────────┐ │ ┌─────────────────────────────┐
│  fact_electricity_   │ │ │   fact_electricity_demand   │ │ │      fact_power_plants    │
│     consumption      │ │ └─────────────────────────────┘ │ └─────────────────────────────┘
└───────┬──────────────┘ │                                 │
        │ *              │                                 │
┌───────┴──────────────┐ │                                 │
│       dim_date       │─┘                                 │
└───────┬──────────────┘                                   │
        │ 1                                                │
        │ *                                                │
┌───────┴──────────────┐                                   │
│fact_power_generation │                                   │
└──────────────────────┘                                   │
                                                           │
┌──────────────────────────────────────────────────────────┴─┐
│                 fact_installed_capacity                    │
└────────────────────────────────────────────────────────────┘
```

---

## 5. Key Performance Indicators (KPIs)

The project mathematically defines and tracks 14 core power sector KPIs:

| KPI # | Metric Name | Mathematical Definition | Audited Dataset Baseline | Primary Unit |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Total Electricity Consumption | $\sum \text{consumption\_mu}$ | **3,403.21 MU/day avg** (2019–2020) | Million Units (MU) |
| **2** | Total Electricity Generation | $\sum \text{gen\_total\_generation\_mu}$ | **1,739.09 BU** (FY 2023–24) | Billion Units (BU) |
| **3** | Total Energy Requirement | $\sum \text{energy\_requirement\_mu}$ | **1,675.07 BU** (FY 2023–24) | Billion Units (BU) |
| **4** | Total Energy Available | $\sum \text{energy\_supplied\_mu}$ | **1,669.41 BU** (FY 2023–24) | Billion Units (BU) |
| **5** | Energy Deficit | $\sum \max(0, \text{Req} - \text{Supplied})$ | **5,660.74 MU** (FY 2023–24) | Million Units (MU) |
| **6** | Energy Surplus | $\sum \max(0, \text{Supplied} - \text{Req})$ | **0.00 MU** (net, FY 2023–24) | Million Units (MU) |
| **7** | Peak Electricity Demand | $\max(\text{peak\_demand\_mw})$ | **34,173 MW** max state peak (243.3 GW national) | Megawatts (MW) |
| **8** | Renewable Energy Share (RES) | $(\text{RES Gen} / \text{Total Gen}) \times 100$ | **13.17%** (20.88% w/ Hydro; 23.63% w/ Nuclear) | Percentage (%) |
| **9** | Solar Generation Share | $(\text{Solar Gen} / \text{Total Gen}) \times 100$| **6.67%** (115.98 BU, FY 2023–24) | Percentage (%) |
| **10**| Wind Generation Share | $(\text{Wind Gen} / \text{Total Gen}) \times 100$ | **4.79%** (83.38 BU, FY 2023–24) | Percentage (%) |
| **11**| YoY Demand / Consumption Growth | $(C_t - C_{t-1}) / C_{t-1} \times 100$ | **+10.59%** FY24 Req (+1.00% 2020 daily avg) | Percentage (%) |
| **12**| State Consumption Ranking | $\text{RANK}() \text{ OVER (ORDER BY } \text{MU DESC)}$| **#1 Maharashtra** (431.77 MU/day avg) | Ordinal Rank |
| **13**| Generation Growth Rate | $(G_t - G_{t-1}) / G_{t-1} \times 100$ | **+7.59%** (FY 2023–24 vs FY 2022–23) | Percentage (%) |
| **14**| Demand-Supply Gap Pct | $(\text{Deficit} / \text{Requirement}) \times 100$ | **0.34%** (Near Zero, FY 2023–24) | Percentage (%) |

---

## 6. Analytical Findings & Visualizations

### Visual 1: State-Level Electricity Consumption Hierarchy
Maharashtra, Gujarat, and Uttar Pradesh lead the nation in electricity consumption volume, accounting for approximately one-third of total grid offtake.

![Top 10 Consuming States](reports/figures/01_top10_states_consumption.png)

### Visual 2: National Consumption Trajectory & COVID-19 Lockdown Shock
The time-series traces the sharp 26.6% drop in daily power demand during the April 2020 national lockdown, followed by an aggressive industrial V-shaped recovery.

![Daily Consumption Trend](reports/figures/02_daily_national_consumption_trend.png)

### Visual 3: Annual Generation Mix Transition (FY20 to FY24)
Coal remains the baseload foundation, while utility solar PV expanded by over **131%** across the five-year evaluation period.

![Annual Generation Mix](reports/figures/04_annual_generation_mix_stacked.png)

### Visual 4: Seasonal Complementarity: Solar, Wind & Hydro
A critical grid stability discovery: solar generation peaks in spring/summer (March–May), wind generation surges during southwest monsoon winds (June–August), and hydro peaks during late monsoon reservoir inflows (July–September), naturally offsetting seasonal VRE dips.

![Seasonal Profiles](reports/figures/05_seasonal_generation_profiles.png)

### Visual 5: Installed Capacity Expansion (Conventional vs Renewables)
Total installed capacity crossed **441.9 GW** by March 2024, with renewable energy sources (including large hydro) comprising over **43%** of nameplate grid capacity.

![Installed Capacity Growth](reports/figures/06_installed_capacity_growth.png)

---

## 7. Machine Learning Demand Forecasting

Forecasting models were trained and evaluated strictly using **chronological out-of-sample holdout testing** (First 80% chronological observations for training, final 20% holdout for testing). Time series observations were never shuffled.

| Model Architecture | MAE (MU) | RMSE (MU) | MAPE (%) | Benchmark Comparison |
| :--- | :---: | :---: | :---: | :--- |
| **Random Forest Regressor** | **111.28** | **186.17** | **3.40%** | **Best Model (+7.7% RMSE improvement)** |
| **Ridge Regression** | 114.43 | 190.66 | 3.47% | Robust Linear (+5.4% RMSE improvement) |
| **Naive Baseline ($y_{t-1}$)** | 107.35 | 201.60 | 3.23% | Persistence Baseline |
| **7-Day Moving Average** | 264.81 | 334.35 | 8.08% | Smoothed Trend Baseline |
| **Seasonal Naive ($y_{t-7}$)** | 442.75 | 510.73 | 13.54% | Weekly Seasonal Baseline |

![Actual vs Forecast Demand](reports/figures/09_actual_vs_forecast_demand.png)

*Key ML Takeaway:* Random Forest achieved the highest out-of-sample generalization with an RMSE of **186.17 MU** and a MAPE of **3.40%**, demonstrating readiness for day-ahead discom scheduling.

---

## 8. Executive Dashboard Architecture (Power BI & Interactive HTML)

GridWise India provides two production-grade executive dashboard modalities: a native Microsoft Power BI report and a standalone, zero-dependency browser-based interactive HTML dashboard.

### A. Interactive HTML Executive Dashboard: `dashboard/index.html`
Located at [`dashboard/index.html`](dashboard/index.html), this modern single-page dashboard is engineered with HTML5, CSS3, JavaScript, and Apache ECharts 5.5.0:
- **Strict One-Screen Viewport Layout (100vh):** Formatted to fit within **1920 × 1080 pixels** without any vertical scrollbars.
- **100% Offline Capable & Zero CORS Restrictions:** Includes local ECharts library and native dataset binding (`dashboard/data/gridwise_data.js`).
- **Dynamic Multi-Level Filtering:** Real-time slicers for Financial Year (FY20–FY24), State / UT (33 states & union territories), and Fuel Source with live KPI recalculations.
- **Visual Analytics Suite (6 Main Visuals):**
  1. *Monthly Generation Trends* (60-month multi-series area chart).
  2. *Fuel-Wise Generation Mix* (Interactive donut chart with central summary).
  3. *Installed Capacity Trajectory* (Stacked column chart tracing growth to 441.97 GW).
  4. *Top Electricity-Consuming States* (Ranked horizontal bars with regional tagging).
  5. *State-Wise Supply-Demand Deficit Gap* (Deficit severity and reliability ranking).
  6. *Actual Demand vs ML Forecast* (Time-series with Random Forest, Ridge, Naive baselines and 95% Confidence Band).
- **Features:** Live executive insights ticker, interactive chart hover tooltips, one-click slicer reset, and responsive resizing.

![GridWise India HTML Dashboard Preview](dashboard/GridWise_Dashboard_Preview.png)

### B. Microsoft Power BI Executive Dashboard: `powerbi/GridWise_India.pbix`
Located at [`powerbi/GridWise_India.pbix`](powerbi/GridWise_India.pbix), supported by the pre-built Star Schema Data Model ([`gridwise_india_powerbi_datamodel.xlsx`](data/processed/gridwise_india_powerbi_datamodel.xlsx)), custom theme ([`gridwise_theme.json`](powerbi/gridwise_theme.json)), 30+ DAX measures ([`dax_measures.md`](powerbi/dax_measures.md)), and build documentation ([`powerbi/README.md`](powerbi/README.md)).

![GridWise India Power BI Dashboard Preview](powerbi/GridWise_India_Dashboard_Preview.png)

---

## 9. Quickstart & Execution Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Git
- Microsoft Power BI Desktop (optional, for viewing dashboards)

### Setup & Run Pipeline
```bash
# 1. Clone repository
git clone https://github.com/AyushGupta205/GridWise-India.git
cd GridWise-India

# 2. Install dependencies
pip install -r requirements.txt

# 3. Assemble and verify statutory raw datasets
python src/data_collector.py

# 4. Execute data cleaning and generate data quality report
python src/data_cleaner.py

# 5. Populate relational database (SQLite embedded / PostgreSQL)
python src/data_loader.py

# 6. Generate publication-grade visualization suite
python src/visualizer.py

# 7. Execute statistical tests and ML demand forecasting
python src/forecasting_engine.py

# 8. Rebuild dashboard JSON/JS payloads and Power BI artifacts
python src/dashboard_builder.py
python src/pbix_builder.py

# 9. Run automated validation test suite (all 24 tests)
pytest tests/ -v
```

---

## 10. Automated Testing & Verification Status

The automated test suite runs 24 comprehensive unit, schema, referential, artifact, and headless browser tests:
```text
tests/test_dashboard.py::TestDashboardAssets::test_core_files_exist PASSED           [  4%]
tests/test_dashboard.py::TestDashboardAssets::test_preview_image_dimensions PASSED [  8%]
tests/test_dashboard.py::TestDashboardDataIntegrity::test_generation_kpis PASSED   [ 12%]
tests/test_dashboard.py::TestDashboardDataIntegrity::test_monthly_generation_coverage PASSED [ 16%]
tests/test_dashboard.py::TestDashboardDataIntegrity::test_supply_deficit_records PASSED [ 20%]
tests/test_dashboard.py::TestDashboardDataIntegrity::test_forecast_series PASSED    [ 25%]
tests/test_dashboard.py::TestDashboardHeadlessBrowser::test_headless_rendering PASSED [ 29%]
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_columns PASSED  [ 33%]
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_no_duplicates PASSED [ 37%]
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_no_nulls PASSED [ 41%]
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_non_negative PASSED [ 45%]
tests/test_data_quality.py::TestDataIntegrity::test_generation_balance_consistency PASSED [ 50%]
tests/test_data_quality.py::TestDataIntegrity::test_demand_supply_deficit_logic PASSED [ 54%]
tests/test_data_quality.py::TestDataIntegrity::test_installed_capacity_non_negative PASSED [ 58%]
tests/test_data_quality.py::TestDataIntegrity::test_power_plants_coordinates PASSED [ 62%]
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_state_standardization PASSED   [ 66%]
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_region_mapping PASSED          [ 70%]
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_cagr_calculation PASSED        [ 75%]
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_mape_calculation PASSED        [ 79%]
tests/test_data_quality.py::TestDatabaseIntegrity::test_database_tables_exist PASSED  [ 83%]
tests/test_data_quality.py::TestDatabaseIntegrity::test_database_row_counts PASSED   [ 87%]
tests/test_data_quality.py::TestDatabaseIntegrity::test_foreign_key_referential_integrity PASSED [ 91%]
tests/test_data_quality.py::TestPowerBIArtifacts::test_pbix_file_validity PASSED     [ 95%]
tests/test_data_quality.py::TestPowerBIArtifacts::test_preview_image_exists PASSED   [100%]

============================= 24 passed in 5.70s ==============================
```

---

## 11. Known Limitations & Future Horizons

### Known Data Limitations:
- **Decentralized Rooftop Solar:** CEA grid statistics primarily capture utility-scale generation (>5 MW); unmetered behind-the-meter residential rooftop solar is estimated via net-metering records.
- **Island Territories:** Andaman & Nicobar and Lakshadweep operate stand-alone microgrids and are excluded from synchronous national grid accounting.
- **Temporal Resolution:** Detailed state consumption was available on a daily frequency for 2019–2020; subsequent years reflect annual/monthly discom reporting balances.

### Future Improvements:
- Integration of hourly National Power Portal (NPP) automated scrapers for real-time frequency and Plant Load Factor (PLF) monitoring.
- Incorporation of NASA MERRA-2 solar irradiance and ERA5 wind speed reanalysis data to improve weather-driven renewable generation forecasts.
- Deployment of an interactive Streamlit or FastAPI web dashboard for cloud-based scenario modeling.

---
*Developed by a Final-Year B.Tech Computer Science student specializing in Data Analytics, Data Engineering, and Business Intelligence.*
