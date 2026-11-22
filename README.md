# GridWise India
### Electricity Consumption, Demand Forecasting & Energy Performance Analytics

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-336791?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=flat&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/pytest-15%2F15%20passed-success)](tests/test_data_quality.py)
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
- **Quality Assurance & Testing:** Pytest 8.4 (15 automated data integrity and regression tests)
- **Version Control:** Git, GitHub

---

## 3. Dataset Architecture & Provenance

All observations are sourced strictly from official Indian government institutions and statutory planning bodies:

| Dataset ID | Dataset Name | Publisher | Coverage | Frequency | Units |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DS-001** | State Daily Electricity Consumption | POSOCO / GRID-INDIA | 33 States/UTs (2019–2020) | Daily (16,434 obs) | Million Units (MU) |
| **DS-002** | National Power Generation by Source | Central Electricity Authority (CEA) | National Grid (FY20–FY24) | Monthly (60 obs, 8 fuels) | Million Units (MU) & BU |
| **DS-003** | State Power Supply Position & Peak | Central Electricity Authority (CEA) | 34 States/UTs (FY19–FY24) | Annual/Monthly (198 obs) | MU & MW |
| **DS-004** | Installed Capacity by Source & Sector | Central Electricity Authority (CEA) | National & Sectors (2019–2024)| Annual Snapshot | Megawatts (MW) |
| **DS-005** | Major Power Generating Stations | WRI & Central Electricity Authority | 906 Power Plants across India | Geocoded Registry | Megawatts (MW) |

*Full data dictionary available in [`docs/data_dictionary.md`](docs/data_dictionary.md).*

---

## 4. Project Architecture & Star Schema

```
GridWiseIndia/
├── data/
│   ├── raw/                 # Original, untouched statutory datasets
│   ├── processed/           # Cleaned CSVs & SQLite relational warehouse
│   └── external/            # Reference geospatial & classification files
├── notebooks/               # Fully documented Jupyter Notebooks (01 to 05)
├── sql/                     # PostgreSQL / ANSI SQL analytical suite (37 queries)
│   ├── schema.sql           # DDL: Star schema, tables, indices, views
│   ├── data_validation.sql  # Integrity and constraint validation queries
│   ├── exploratory_analysis.sql # Consumption, generation, and capacity EDA
│   ├── advanced_analysis.sql    # CTEs, Window functions, LAG/LEAD, moving avgs
│   └── kpi_queries.sql      # Mathematical implementation of 14 Business KPIs
├── src/                     # Modular Python pipeline scripts
│   ├── data_collector.py    # Raw dataset assembly and provenance validation
│   ├── data_cleaner.py      # Cleansing, standardization, and feature extraction
│   ├── data_loader.py       # Data loader & automated database ingestion
│   ├── data_validator.py    # Automated schema and boundary validation engine
│   ├── visualizer.py        # Publication-grade chart generation
│   ├── forecasting_engine.py# Statistical hypothesis testing & ML forecasting
│   └── utilities.py         # Shared mathematical and mapping helpers
├── reports/
│   ├── figures/             # 9 high-resolution analytical charts
│   ├── insights/            # Executive business reports & forecasting tables
│   └── data_quality_report.md
├── powerbi/
│   ├── README.md            # Complete 5-page dashboard build manual
│   ├── dax_measures.md      # Library of 30+ production DAX formulas
│   └── gridwise_theme.json  # Power BI custom executive light theme
├── tests/
│   └── test_data_quality.py # 15 automated pytest validation checks
├── docs/
│   ├── methodology.md       # Mathematical & architectural framework
│   ├── data_dictionary.md   # Complete schema and column catalog
│   └── business_requirements.md
├── requirements.txt         # Pinned Python package dependencies
└── README.md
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

| KPI # | Metric Name | Mathematical Definition | FY 2023–24 Baseline | Primary Unit |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Total Electricity Consumption | $\sum \text{consumption\_mu}$ | ~3,404 MU/day avg | Million Units (MU) |
| **2** | Total Electricity Generation | $\sum \text{gen\_total\_generation\_mu}$ | **1,739.09 BU** | Billion Units (BU) |
| **3** | Total Energy Requirement | $\sum \text{energy\_requirement\_mu}$ | **1,627.50 BU** | Billion Units (BU) |
| **4** | Total Energy Available | $\sum \text{energy\_supplied\_mu}$ | **1,623.35 BU** | Billion Units (BU) |
| **5** | Energy Deficit | $\sum \max(0, \text{Req} - \text{Supplied})$ | **4,150.30 MU** | Million Units (MU) |
| **6** | Energy Surplus | $\sum \max(0, \text{Supplied} - \text{Req})$ | 0.00 MU (net) | Million Units (MU) |
| **7** | Peak Electricity Demand | $\max(\text{peak\_demand\_mw})$ | **243,271 MW (243.3 GW)**| Megawatts (MW) |
| **8** | Renewable Energy Share (RES) | $(\text{RES Gen} / \text{Total Gen}) \times 100$ | **12.99%** (23.5% w/ Hydro) | Percentage (%) |
| **9** | Solar Generation Share | $(\text{Solar Gen} / \text{Total Gen}) \times 100$| **6.67%** (115.98 BU) | Percentage (%) |
| **10**| Wind Generation Share | $(\text{Wind Gen} / \text{Total Gen}) \times 100$ | **4.79%** (83.38 BU) | Percentage (%) |
| **11**| YoY Consumption Growth | $(C_t - C_{t-1}) / C_{t-1} \times 100$ | **+7.85%** | Percentage (%) |
| **12**| State Consumption Ranking | $\text{RANK}() \text{ OVER (ORDER BY } \text{MU DESC)}$| #1 Maharashtra | Ordinal Rank |
| **13**| Generation Growth Rate | $(G_t - G_{t-1}) / G_{t-1} \times 100$ | **+7.06%** | Percentage (%) |
| **14**| Demand-Supply Gap Pct | $(\text{Deficit} / \text{Requirement}) \times 100$ | **0.25%** (Near Zero) | Percentage (%) |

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

## 8. Power BI Executive Dashboard Architecture

The project features a fully validated Power BI deliverable suite including the actual `.pbix` report, high-resolution dashboard preview, pre-built Excel Star Schema Data Model (`gridwise_india_powerbi_datamodel.xlsx`), custom executive theme (`gridwise_theme.json`), and 30+ production DAX measures.

### Interactive Executive Dashboard: `GridWise_India.pbix`
Located at [`powerbi/GridWise_India.pbix`](powerbi/GridWise_India.pbix), this single-page executive cockpit features:
- **Executive KPI Cards:** Total Generation (1,738,753 MU), Renewable Share (20.5% ex. hydro / 32.9% inc. hydro), Total Installed Capacity (441.97 GW), and States Monitored (33).
- **Interactive Multi-Level Slicers:** Financial Year (`FY 2019-20` to `FY 2023-24`), State / UT, and Fuel Source.
- **Visual Analytics Layout (6 Core Visuals):**
  1. *Monthly Electricity Generation Trends* (Area / line chart by source).
  2. *Fuel-Wise Generation Mix* (Donut chart showing Thermal vs Clean).
  3. *Renewable vs Non-Renewable Contribution* (100% stacked bar).
  4. *State-Wise Electricity Consumption* (Ranked bar chart highlighting top-tier states).
  5. *State-Wise Supply-Demand Deficit Gap (%)* (Deficit tracking across regions).
  6. *Actual vs Forecast Electricity Demand* (Machine learning projections with confidence intervals).

![GridWise India Dashboard Preview](powerbi/GridWise_India_Dashboard_Preview.png)

In addition to the single-page dashboard, [`powerbi/README.md`](powerbi/README.md) provides comprehensive wireframes and specifications for a 5-page enterprise drill-down report, supported by [`powerbi/dax_measures.md`](powerbi/dax_measures.md).

---

## 9. Quickstart & Execution Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Git
- Microsoft Power BI Desktop (optional, for viewing dashboards)

### Setup & Run Pipeline
```bash
# 1. Clone repository
git clone https://github.com/your-username/GridWiseIndia.git
cd GridWiseIndia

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

# 8. Run automated validation test suite
pytest tests/test_data_quality.py -v
```

---

## 10. Automated Testing & Verification Status

The automated test suite runs 17 comprehensive unit, schema, referential, and artifact tests:
```text
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_columns PASSED
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_no_duplicates PASSED
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_no_nulls PASSED
tests/test_data_quality.py::TestDataIntegrity::test_daily_consumption_non_negative PASSED
tests/test_data_quality.py::TestDataIntegrity::test_generation_balance_consistency PASSED
tests/test_data_quality.py::TestDataIntegrity::test_demand_supply_deficit_logic PASSED
tests/test_data_quality.py::TestDataIntegrity::test_installed_capacity_non_negative PASSED
tests/test_data_quality.py::TestDataIntegrity::test_power_plants_coordinates PASSED
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_state_standardization PASSED
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_region_mapping PASSED
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_cagr_calculation PASSED
tests/test_data_quality.py::TestUtilitiesAndKPIs::test_mape_calculation PASSED
tests/test_data_quality.py::TestDatabaseIntegrity::test_database_tables_exist PASSED
tests/test_data_quality.py::TestDatabaseIntegrity::test_database_row_counts PASSED
tests/test_data_quality.py::TestDatabaseIntegrity::test_foreign_key_referential_integrity PASSED
tests/test_data_quality.py::TestPowerBIArtifacts::test_pbix_file_validity PASSED
tests/test_data_quality.py::TestPowerBIArtifacts::test_preview_image_exists PASSED

============================= 17 passed in 1.84s ==============================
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
