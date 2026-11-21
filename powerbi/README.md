# GridWise India – Power BI Dashboard Architecture & Build Specifications

This guide provides the complete blueprint and step-by-step instructions for assembling the **GridWise India Power BI Dashboard**. It includes data modeling, relational schema mappings, visual layouts across all 5 report pages, interactive slicers, drill-through workflows, and light-theme aesthetic guidelines.

---

## 1. Dashboard Theme & Visual Design System

The dashboard strictly adheres to an executive, distraction-free modern light theme designed for readability and corporate business intelligence presentations.

### Color Palette (Hex Codes)
| UI Element | Color Name | Hex Code | Visual Application |
| :--- | :--- | :--- | :--- |
| **Canvas Background** | Pure White | `#FFFFFF` | Global report page canvas |
| **Card / Visual Surface** | Cloud Surface | `#F8FAFC` | Tile container backgrounds |
| **Borders & Dividers** | Border Grey | `#E2E8F0` | Visual card outline (8px rounded corners) |
| **Primary Typography** | Deep Slate Navy | `#0F172A` | KPI callouts, headers, bold metrics |
| **Secondary Typography** | Muted Slate | `#64748B` | Category labels, subtitles, axis text |
| **Primary Accent** | Electric Cyan | `#0284C7` | Conventional thermal/grid demand trends |
| **Success / Green Accent** | Emerald Green | `#10B981` | Renewable generation, zero deficit, surplus |
| **Warning Accent** | Solar Amber | `#F59E0B` | Moderate deficit, solar PV generation |
| **Alert Accent** | Crimson Red | `#EF4444` | High deficit alerts, lockdown events |

> **Quick Setup:** Import `powerbi/gridwise_theme.json` in Power BI Desktop via **View -> Themes -> Browse for themes**.

---

## 2. Data Model & Star Schema Relationships

The dashboard is powered by a high-performance dimensional star schema.

```
                  ┌─────────────────┐
                  │   dim_region    │
                  └────────┬────────┘
                           │ 1
                           │
                           │ *
                  ┌────────┴────────┐
                  │    dim_state    │
                  └────────┬────────┘
                           │ 1
                           ├────────────────────────────┐
                           │ *                          │ *
        ┌──────────────────┴─────────────┐   ┌──────────┴───────────────┐
        │   fact_electricity_consumption │   │ fact_electricity_demand  │
        └──────────────────┬─────────────┘   └──────────┬───────────────┘
                           │ *                          │ *
                           │                            │
                  ┌────────┴────────┐                   │
                  │    dim_date     │                   │
                  └────────┬────────┘                   │
                           │ 1                          │
                           │ *                          │
        ┌──────────────────┴─────────────┐              │
        │     fact_power_generation      │              │
        └────────────────────────────────┘              │
                                                        │
        ┌────────────────────────────────┐              │
        │     fact_installed_capacity    │──────────────┘
        └────────────────────────────────┘
```

### Table Mappings & Key Cardinalities:
1. `dim_region` (1) $\rightarrow$ `dim_state` (*) on `region_code` (Single direction)
2. `dim_state` (1) $\rightarrow$ `fact_electricity_consumption` (*) on `state_id` (Single direction)
3. `dim_state` (1) $\rightarrow$ `fact_electricity_demand` (*) on `state_id` (Single direction)
4. `dim_date` (1) $\rightarrow$ `fact_electricity_consumption` (*) on `date_id` (Single direction)
5. `dim_date` (1) $\rightarrow$ `fact_power_generation` (*) on `date_id` (Single direction)

---

## 3. Five-Page Detailed Report Specifications

### Page 1: India Energy Overview
**Purpose:** Executive landing view of national power generation, consumption, peak demand, and renewable transition.

* **Top Header & Global Slicers (Y: 10 to 60px):**
  - Title: **GridWise India – National Energy Intelligence Overview**
  - Slicers: Fiscal Year (`dim_date[fiscal_year]`), Region (`dim_region[region_name]`).
* **KPI Callout Cards (Y: 80 to 180px):**
  1. *Total Electricity Generation:* `[Total Generation (BU)]`
  2. *Total Electricity Consumption:* `[Total Consumption (BU)]`
  3. *Peak Electricity Demand:* `[Max Peak Demand (MW)]`
  4. *Renewable Energy Share:* `[Renewable Energy Share (%)]`
  5. *National Supply Deficit Rate:* `[Energy Deficit Rate (%)]`
* **Visual 1 (Line Chart - Left):**
  - *Title:* All-India Daily Electricity Consumption Trend (MU)
  - *X-Axis:* `dim_date[date_id]`
  - *Y-Axis:* `[Total Consumption (MU)]`
  - *Secondary Y-Axis:* `[30-Day Moving Average (MU)]`
* **Visual 2 (Filled Map / Shape Map - Center):**
  - *Title:* State-wise Electricity Consumption Density
  - *Location:* `dim_state[state_name]`
  - *Color Saturation:* `[Total Consumption (MU)]`
* **Visual 3 (Donut Chart - Right):**
  - *Title:* Fuel-wise Generation Mix Distribution
  - *Legend:* Fuel Categories (Coal, Gas, Hydro, Solar, Wind, Nuclear)
  - *Values:* `[Total Generation (MU)]`
* **Executive Summary Insight Card (Bottom):**
  - Key finding highlights: Highest consuming state, renewable transition growth rate, and average daily consumption.

---

### Page 2: State-wise Analytics
**Purpose:** Granular benchmarking of individual Indian states, regional rankings, and consumption growth.

* **Top Controls:**
  - State Multi-select Slicer (`dim_state[state_name]`)
  - Region Tile Slicer (`dim_region[region_name]`)
* **Visual 1 (Horizontal Bar Chart - Top Left):**
  - *Title:* State Rankings by Total Consumption (MU)
  - *Y-Axis:* `dim_state[state_name]` (Sorted by `[Total Consumption (MU)]` DESC)
  - *X-Axis:* `[Total Consumption (MU)]`
  - *Data Label:* Value in BU (`[Total Consumption (BU)]`)
* **Visual 2 (Column Chart - Top Right):**
  - *Title:* Average Daily Consumption by State & Region
  - *X-Axis:* `dim_state[state_name]`
  - *Y-Axis:* `[Average Daily Consumption (MU)]`
  - *Legend:* `dim_region[region_name]`
* **Visual 3 (Matrix Grid - Bottom Full Width):**
  - *Rows:* `dim_region[region_name]`, `dim_state[state_name]`
  - *Columns:* `dim_date[fiscal_year]`
  - *Values:* `[Total Consumption (MU)]`, `[Average Daily Consumption (MU)]`, `[State Share of National (%)]`, `[State Consumption Rank]`
  - *Conditional Formatting:* Data bars on `[Total Consumption (MU)]`.

---

### Page 3: Demand and Supply Analysis
**Purpose:** In-depth evaluation of energy requirements, availability, peak demand loads, and regional deficit tracking.

* **KPI Callout Cards:**
  - *Total Energy Requirement:* `[Energy Requirement (MU)]`
  - *Total Energy Available:* `[Energy Supplied (MU)]`
  - *Energy Deficit:* `[Energy Deficit (MU)]`
  - *Peak Deficit:* `[Max Peak Deficit (MW)]`
* **Visual 1 (Clustered Column Chart - Top):**
  - *Title:* Energy Requirement vs Energy Supplied by State (MU)
  - *X-Axis:* `dim_state[state_name]`
  - *Series:* `[Energy Requirement (MU)]` (Navy), `[Energy Supplied (MU)]` (Emerald Green)
* **Visual 2 (Line and Clustered Column Chart - Center):**
  - *Title:* Historical Peak Demand (MW) & Peak Deficit (%) Trend
  - *X-Axis:* `fact_electricity_demand[fiscal_year]`
  - *Column Y-Axis:* `[Max Peak Demand (MW)]`, `[Max Peak Met (MW)]`
  - *Line Y-Axis:* `[Energy Deficit Rate (%)]`
* **Visual 3 (Scatter / Bubble Plot - Bottom):**
  - *Title:* State Deficit Severity vs Peak Demand Scale
  - *X-Axis:* `[Max Peak Demand (MW)]`
  - *Y-Axis:* `[Energy Deficit Rate (%)]`
  - *Bubble Size:* `[Energy Deficit (MU)]`
  - *Details:* `dim_state[state_name]`

---

### Page 4: Renewable Energy Analytics
**Purpose:** Tracking India's clean energy transition, solar vs wind dynamics, and capacity additions.

* **KPI Cards:**
  - *Total Renewable Generation:* `[Renewable Generation RES (MU)]`
  - *Solar Generation:* `[Solar Generation (MU)]`
  - *Wind Generation:* `[Wind Generation (MU)]`
  - *Total Clean Energy Share:* `[Total Clean Energy Share (%)]`
* **Visual 1 (100% Stacked Area Chart - Top):**
  - *Title:* Generation Mix Transition: Fossil vs Clean Energy
  - *X-Axis:* `fact_power_generation[date_id]` (Monthly)
  - *Values:* Thermal, Large Hydro, Nuclear, Solar, Wind, Other RES
* **Visual 2 (Dual-Axis Line Chart - Center Left):**
  - *Title:* Solar PV vs Wind Seasonal Generation Complementarity
  - *X-Axis:* Month of Year (Jan - Dec)
  - *Y-Axis 1:* `[Solar Generation (MU)]` (Amber)
  - *Y-Axis 2:* `[Wind Generation (MU)]` (Green)
* **Visual 3 (Stacked Bar Chart - Center Right):**
  - *Title:* Installed Generation Capacity by Source and Sector (MW)
  - *X-Axis:* `fact_installed_capacity[fiscal_year]`
  - *Y-Axis:* `fact_installed_capacity[capacity_mw]`
  - *Legend:* `fact_installed_capacity[fuel_source]`

---

### Page 5: Forecasting and Insights
**Purpose:** Out-of-sample machine learning demand forecasts, error evaluations, and strategic planning recommendations.

* **KPI Cards:**
  - *Random Forest Forecast MAPE:* `3.40%`
  - *Ridge Regression Forecast MAPE:* `3.47%`
  - *Naive Baseline MAPE:* `13.54%`
  - *Forecast Error Reduction:* `+45.6% vs Baseline`
* **Visual 1 (Line Chart with Confidence Bounds - Top):**
  - *Title:* Actual National Demand vs Machine Learning Forecast (Out-of-Sample Holdout Period)
  - *X-Axis:* Date (`dim_date[date_id]`)
  - *Series:* Actual Demand (Dark Navy), Ridge Regression (Cyan Dashed), Random Forest (Green Dash-Dot), Seasonal Baseline (Grey Dotted)
* **Visual 2 (Model Performance Table - Bottom Left):**
  - Table showing Model Name, MAE (MU), RMSE (MU), MAPE (%), and Improvement over Baseline.
* **Visual 3 (Strategic Policy Insights Panel - Bottom Right):**
  - Evidence-based energy planning takeaways:
    1. Grid flexibility needs for monsoon wind surges.
    2. Solar midday duck-curve mitigation through battery storage (BESS) and pumped hydro.
    3. State distribution strengthening in eastern and north-eastern regions to eliminate localized deficits.

---

## 4. How to Build the Dashboard in Power BI Desktop

1. **Launch Power BI Desktop** (available locally on this system).
2. Click **Get Data -> Excel workbook**.
3. Select `d:\GridWiseIndia\data\processed\gridwise_india_powerbi_datamodel.xlsx`.
4. Select all sheets (`dim_region`, `dim_state`, `dim_date`, `fact_consumption`, `fact_generation`, `fact_demand_supply`, `fact_capacity`, `fact_power_plants`). Click **Load**.
5. Switch to **Model View** and verify the star-schema relationships matching the diagram in Section 2.
6. Click **View -> Themes -> Browse for themes**, select `d:\GridWiseIndia\powerbi\gridwise_theme.json`.
7. Create a new measure table `_Measures` and paste the DAX formulas from `powerbi/dax_measures.md`.
8. Assemble the 5 report pages matching the visual coordinates and field mappings detailed above.
9. Save the project as `GridWise_India_Analytics.pbix`.
