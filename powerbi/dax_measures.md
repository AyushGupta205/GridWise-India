# GridWise India – Production DAX Measures Reference Library

This document contains the complete collection of Data Analysis Expressions (DAX) measures engineered for the **GridWise India** Power BI analytical dashboard.

---

## 1. Table of Contents
1. Core Aggregations & Volume Measures
2. Generation Mix & Renewable Contribution Measures
3. Demand & Supply Gap Measures
4. Time Intelligence & Growth Measures
5. Regional & State Ranking Measures
6. Forecast & Error Metrics
7. Dynamic Card & Formatting Measures

---

## 2. Core Aggregations & Volume Measures

### Measure 1.1: Total Electricity Consumption (MU)
```dax
Total Consumption (MU) = 
SUM(fact_electricity_consumption[consumption_mu])
```
*Description:* Sum of daily state grid electricity consumption in Million Units (MU).  
*Format:* `#,##0.00`

### Measure 1.2: Total Electricity Consumption (BU)
```dax
Total Consumption (BU) = 
DIVIDE([Total Consumption (MU)], 1000, 0)
```
*Description:* Total consumption converted to Billion Units (BU / TWh).  
*Format:* `#,##0.000 "BU"`

### Measure 1.3: Average Daily Consumption (MU)
```dax
Average Daily Consumption (MU) = 
AVERAGEX(
    VALUES(dim_date[date_id]),
    [Total Consumption (MU)]
)
```
*Description:* Average national electricity consumption per recorded calendar day.  
*Format:* `#,##0.00 "MU"`

### Measure 1.4: Peak Day Consumption (MU)
```dax
Peak Day Consumption (MU) = 
MAXX(
    VALUES(dim_date[date_id]),
    [Total Consumption (MU)]
)
```
*Description:* Highest national consumption recorded on a single day.  
*Format:* `#,##0.00 "MU"`

---

## 3. Generation Mix & Renewable Contribution Measures

### Measure 2.1: Total Generation (MU)
```dax
Total Generation (MU) = 
SUM(fact_power_generation[gen_total_generation_mu])
```
*Description:* Total gross electricity generated at utility scale.  
*Format:* `#,##0.00`

### Measure 2.2: Total Generation (BU)
```dax
Total Generation (BU) = 
DIVIDE([Total Generation (MU)], 1000, 0)
```
*Description:* Total generation in Billion Units.  
*Format:* `#,##0.000 "BU"`

### Measure 2.3: Thermal Generation (MU)
```dax
Thermal Generation (MU) = 
SUM(fact_power_generation[gen_total_thermal_mu])
```
*Description:* Sum of coal, gas, and lignite/diesel thermal generation.  
*Format:* `#,##0.00`

### Measure 2.4: Renewable Generation - RES (MU)
```dax
Renewable Generation RES (MU) = 
SUM(fact_power_generation[gen_total_res_mu])
```
*Description:* Generation from solar PV, wind turbines, biomass, and small hydro (<25 MW).  
*Format:* `#,##0.00`

### Measure 2.5: Solar Generation (MU)
```dax
Solar Generation (MU) = 
SUM(fact_power_generation[gen_solar_mu])
```
*Description:* Total utility-scale solar generation in MU.  
*Format:* `#,##0.00`

### Measure 2.6: Wind Generation (MU)
```dax
Wind Generation (MU) = 
SUM(fact_power_generation[gen_wind_mu])
```
*Description:* Total utility-scale wind generation in MU.  
*Format:* `#,##0.00`

### Measure 2.7: Large Hydro Generation (MU)
```dax
Hydro Generation (MU) = 
SUM(fact_power_generation[gen_hydro_mu])
```
*Description:* Generation from large hydroelectric installations.  
*Format:* `#,##0.00`

### Measure 2.8: Renewable Energy Share (%)
```dax
Renewable Energy Share (%) = 
DIVIDE([Renewable Generation RES (MU)], [Total Generation (MU)], 0) * 100
```
*Description:* Renewable contribution percentage (excluding large hydro) per CEA definitions.  
*Format:* `0.00 "%"`

### Measure 2.9: Total Clean Energy Share (%)
```dax
Total Clean Energy Share (%) = 
DIVIDE(
    [Renewable Generation RES (MU)] + [Hydro Generation (MU)] + SUM(fact_power_generation[gen_nuclear_mu]),
    [Total Generation (MU)],
    0
) * 100
```
*Description:* Non-fossil clean energy share (RES + Large Hydro + Nuclear).  
*Format:* `0.00 "%"`

---

## 4. Demand & Supply Gap Measures

### Measure 3.1: Energy Requirement (MU)
```dax
Energy Requirement (MU) = 
SUM(fact_electricity_demand[energy_requirement_mu])
```
*Description:* Total state energy requirement recorded by CEA.  
*Format:* `#,##0.00`

### Measure 3.2: Energy Supplied (MU)
```dax
Energy Supplied (MU) = 
SUM(fact_electricity_demand[energy_supplied_mu])
```
*Description:* Total energy delivered to consumer networks by utilities.  
*Format:* `#,##0.00`

### Measure 3.3: Energy Deficit (MU)
```dax
Energy Deficit (MU) = 
SUM(fact_electricity_demand[energy_deficit_mu])
```
*Description:* Unserved electricity due to commercial, peaking, or transmission limits.  
*Format:* `#,##0.00`

### Measure 3.4: Energy Deficit Rate (%)
```dax
Energy Deficit Rate (%) = 
DIVIDE([Energy Deficit (MU)], [Energy Requirement (MU)], 0) * 100
```
*Description:* National / state deficit percentage of requirement.  
*Format:* `0.00 "%"`

### Measure 3.5: Peak Demand (MW)
```dax
Max Peak Demand (MW) = 
MAX(fact_electricity_demand[peak_demand_mw])
```
*Description:* Highest recorded instantaneous peak load.  
*Format:* `#,##0 "MW"`

### Measure 3.6: Peak Demand Met (MW)
```dax
Max Peak Met (MW) = 
MAX(fact_electricity_demand[peak_met_mw])
```
*Description:* Highest peak capacity delivered by utilities.  
*Format:* `#,##0 "MW"`

### Measure 3.7: Peak Deficit (MW)
```dax
Max Peak Deficit (MW) = 
[Max Peak Demand (MW)] - [Max Peak Met (MW)]
```
*Description:* Unmet instantaneous peak demand in Megawatts.  
*Format:* `#,##0 "MW"`

---

## 5. Time Intelligence & Growth Measures

### Measure 4.1: Previous Month Consumption (MU)
```dax
Previous Month Consumption (MU) = 
CALCULATE(
    [Total Consumption (MU)],
    DATEADD(dim_date[date_id], -1, MONTH)
)
```
*Description:* Prior month consumption volume for period-over-period comparisons.  
*Format:* `#,##0.00`

### Measure 4.2: Month-over-Month Consumption Growth (%)
```dax
MoM Consumption Growth (%) = 
VAR PrevMonth = [Previous Month Consumption (MU)]
VAR CurrentMonth = [Total Consumption (MU)]
RETURN
IF(
    ISBLANK(PrevMonth) || PrevMonth = 0,
    BLANK(),
    DIVIDE(CurrentMonth - PrevMonth, PrevMonth, 0) * 100
)
```
*Description:* Percentage change in consumption compared to the previous month.  
*Format:* `+0.00 %;-0.00 %;0.00 %`

### Measure 4.3: 7-Day Moving Average Consumption (MU)
```dax
7-Day Moving Average (MU) = 
AVERAGEX(
    DATESINPERIOD(dim_date[date_id], LASTDATE(dim_date[date_id]), -7, DAY),
    [Total Consumption (MU)]
)
```
*Description:* Trailing 7-day smoothed national consumption.  
*Format:* `#,##0.00`

### Measure 4.4: 30-Day Moving Average Consumption (MU)
```dax
30-Day Moving Average (MU) = 
AVERAGEX(
    DATESINPERIOD(dim_date[date_id], LASTDATE(dim_date[date_id]), -30, DAY),
    [Total Consumption (MU)]
)
```
*Description:* Trailing 30-day baseline trend line.  
*Format:* `#,##0.00`

---

## 6. Regional & State Ranking Measures

### Measure 5.1: State Consumption Rank
```dax
State Consumption Rank = 
RANKX(
    ALLSELECTED(dim_state[state_name]),
    [Total Consumption (MU)],
    ,
    DESC,
    Dense
)
```
*Description:* Dynamic state rank based on user slicers and filters.  
*Format:* `0`

### Measure 5.2: State Share of National Consumption (%)
```dax
State Share of National (%) = 
DIVIDE(
    [Total Consumption (MU)],
    CALCULATE([Total Consumption (MU)], ALL(dim_state)),
    0
) * 100
```
*Description:* Proportion of national power consumption attributed to the selected state.  
*Format:* `0.00 "%"`

---

## 7. Dynamic Visual Formatting Measures

### Measure 6.1: Deficit Alert KPI Color
```dax
Deficit Alert Color = 
SWITCH(
    TRUE(),
    [Energy Deficit Rate (%)] == 0.0, "#10B981",    -- Green (Zero deficit)
    [Energy Deficit Rate (%)] < 1.0, "#0284C7",     -- Blue (Normal low deficit)
    [Energy Deficit Rate (%)] < 2.5, "#F59E0B",     -- Amber (Moderate alert)
    "#EF4444"                                        -- Red (Severe shortage)
)
```
*Description:* Hex color code for conditional card backgrounds and bar fills.

### Measure 6.2: Dynamic Subtitle Text
```dax
Dynamic Subtitle Text = 
VAR SelectedFY = SELECTEDVALUE(dim_date[fiscal_year], "All FYs")
VAR SelectedRegion = SELECTEDVALUE(dim_region[region_name], "All India")
RETURN
"Region: " & SelectedRegion & " | Period: " & SelectedFY & " | Units: Million Units (MU)"
```
*Description:* Dynamic contextual report banner subtitle for charts.
