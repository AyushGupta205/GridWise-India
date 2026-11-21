-- =====================================================================
-- GridWise India: Business Key Performance Indicators (KPIs) SQL Suite
-- Formal definitions, mathematical formulations, units, and SQL queries
-- for the 14 core Power Sector KPIs
-- =====================================================================

-- ---------------------------------------------------------------------
-- KPI 1: Total Electricity Consumption
-- Definition: Cumulative electricity consumed across recorded states/UTs
-- Formula: SUM(consumption_mu)
-- Unit: Million Units (MU) [1 MU = 1 GWh = 10^6 kWh]
-- ---------------------------------------------------------------------
SELECT
    'KPI 1: Total Electricity Consumption' AS kpi_name,
    fiscal_year,
    ROUND(SUM(consumption_mu), 2) AS total_consumption_mu,
    ROUND(SUM(consumption_mu) / 1000.0, 3) AS total_consumption_bu,
    'MU / BU' AS unit,
    'Represents gross state grid offtake recorded by POSOCO.' AS limitations
FROM fact_electricity_consumption c
JOIN dim_date d ON c.date_id = d.date_id
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 2: Total Electricity Generation
-- Definition: Gross electricity generated at utility scale across all fuel modes
-- Formula: SUM(gen_total_generation_mu)
-- Unit: Million Units (MU) & Billion Units (BU)
-- ---------------------------------------------------------------------
SELECT
    'KPI 2: Total Electricity Generation' AS kpi_name,
    fiscal_year,
    ROUND(SUM(gen_total_generation_mu), 2) AS total_generation_mu,
    ROUND(SUM(gen_total_generation_bu), 3) AS total_generation_bu,
    'MU / BU' AS unit,
    'Excludes unmetered off-grid captive and decentralized rooftop arrays.' AS limitations
FROM fact_power_generation
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 3 & 4: Total Energy Requirement & Total Energy Availability
-- Definition: Unconstrained customer demand vs actual energy supplied by utilities
-- Formula: Requirement = SUM(energy_requirement_mu), Availability = SUM(energy_supplied_mu)
-- Unit: Million Units (MU)
-- ---------------------------------------------------------------------
SELECT
    'KPI 3 & 4: Requirement & Availability' AS kpi_name,
    fiscal_year,
    ROUND(SUM(energy_requirement_mu), 2) AS total_requirement_mu,
    ROUND(SUM(energy_supplied_mu), 2) AS total_availability_mu,
    'MU' AS unit,
    'Compiled from CEA Monthly Power Supply Position reports.' AS limitations
FROM fact_electricity_demand
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 5 & 6: Energy Deficit & Energy Surplus
-- Definition: Unserved energy demand (Deficit) or net excess generation headroom (Surplus)
-- Formula: Deficit = SUM(MAX(0, Requirement - Supplied))
--          Surplus = SUM(MAX(0, Supplied - Requirement))
-- Unit: Million Units (MU)
-- ---------------------------------------------------------------------
SELECT
    'KPI 5 & 6: Energy Deficit & Surplus' AS kpi_name,
    fiscal_year,
    ROUND(SUM(CASE WHEN energy_requirement_mu > energy_supplied_mu THEN energy_requirement_mu - energy_supplied_mu ELSE 0 END), 2) AS total_energy_deficit_mu,
    ROUND(SUM(CASE WHEN energy_supplied_mu > energy_requirement_mu THEN energy_supplied_mu - energy_requirement_mu ELSE 0 END), 2) AS total_energy_surplus_mu,
    'MU' AS unit,
    'Deficits represent peak load shedding or transmission bottlenecks.' AS limitations
FROM fact_electricity_demand
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 7: Peak Electricity Demand & Peak Met
-- Definition: Highest instantaneous power drawn from the grid during the fiscal period
-- Formula: MAX(peak_demand_mw), MAX(peak_met_mw)
-- Unit: Megawatts (MW) and Gigawatts (GW)
-- ---------------------------------------------------------------------
SELECT
    'KPI 7: Peak Electricity Demand' AS kpi_name,
    fiscal_year,
    ROUND(MAX(peak_demand_mw), 2) AS max_peak_demand_mw,
    ROUND(MAX(peak_met_mw), 2) AS max_peak_met_mw,
    ROUND(MAX(peak_demand_mw) / 1000.0, 2) AS max_peak_demand_gw,
    ROUND(MAX(peak_deficit_mw), 2) AS max_peak_deficit_mw,
    'MW / GW' AS unit,
    'Peak values reflect state-level non-coincident instantaneous peaks.' AS limitations
FROM fact_electricity_demand
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 8: Renewable Energy Share (Excluding & Including Large Hydro)
-- Definition: Percentage of total generation derived from renewable sources
-- Formula: (SUM(RES Generation) / SUM(Total Generation)) * 100
-- Unit: Percentage (%)
-- ---------------------------------------------------------------------
SELECT
    'KPI 8: Renewable Energy Share' AS kpi_name,
    fiscal_year,
    ROUND(SUM(gen_total_res_mu), 2) AS res_generation_mu,
    ROUND(SUM(gen_total_generation_mu), 2) AS total_generation_mu,
    ROUND((SUM(gen_total_res_mu) / SUM(gen_total_generation_mu)) * 100, 2) AS res_share_pct,
    ROUND(((SUM(gen_total_res_mu) + SUM(gen_hydro_mu)) / SUM(gen_total_generation_mu)) * 100, 2) AS renewable_inc_hydro_share_pct,
    '%' AS unit,
    'Standard CEA reporting distinguishes RES from Large Hydro (>25 MW).' AS limitations
FROM fact_power_generation
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 9 & 10: Solar Generation Share & Wind Generation Share
-- Definition: Percentage contribution of solar PV and wind turbines to total generation
-- Formula: (SUM(Solar or Wind) / SUM(Total Generation)) * 100
-- Unit: Percentage (%)
-- ---------------------------------------------------------------------
SELECT
    'KPI 9 & 10: Solar & Wind Share' AS kpi_name,
    fiscal_year,
    ROUND(SUM(gen_solar_mu), 2) AS solar_gen_mu,
    ROUND(SUM(gen_wind_mu), 2) AS wind_gen_mu,
    ROUND((SUM(gen_solar_mu) / SUM(gen_total_generation_mu)) * 100, 2) AS solar_share_pct,
    ROUND((SUM(gen_wind_mu) / SUM(gen_total_generation_mu)) * 100, 2) AS wind_share_pct,
    '%' AS unit,
    'Variable Renewable Energy (VRE) generation varies heavily with weather/monsoons.' AS limitations
FROM fact_power_generation
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 11: Year-over-Year (YoY) Consumption Growth
-- Definition: Percentage annual expansion in electricity consumption
-- Formula: ((Consumption_t - Consumption_{t-1}) / Consumption_{t-1}) * 100
-- Unit: Percentage (%)
-- ---------------------------------------------------------------------
WITH annual_cons AS (
    SELECT
        d.fiscal_year,
        SUM(c.consumption_mu) AS total_cons_mu
    FROM fact_electricity_consumption c
    JOIN dim_date d ON c.date_id = d.date_id
    GROUP BY d.fiscal_year
)
SELECT
    'KPI 11: YoY Consumption Growth' AS kpi_name,
    fiscal_year,
    ROUND(total_cons_mu, 2) AS annual_consumption_mu,
    LAG(ROUND(total_cons_mu, 2), 1) OVER (ORDER BY fiscal_year) AS prev_year_cons_mu,
    ROUND(
        (total_cons_mu - LAG(total_cons_mu, 1) OVER (ORDER BY fiscal_year)) /
        NULLIF(LAG(total_cons_mu, 1) OVER (ORDER BY fiscal_year), 0) * 100, 2
    ) AS yoy_consumption_growth_pct,
    '%' AS unit,
    'FY 2020-21 reflects pandemic industrial curtailment.' AS limitations
FROM annual_cons
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 12: State-wise Electricity Consumption Ranking
-- Definition: National ranking of all 33 states/UTs by total consumption volume
-- Formula: RANK() OVER (ORDER BY SUM(consumption_mu) DESC)
-- Unit: Ordinal Rank (1 to 33)
-- ---------------------------------------------------------------------
SELECT
    'KPI 12: State Consumption Ranking' AS kpi_name,
    s.state_name,
    r.region_name,
    ROUND(SUM(c.consumption_mu), 2) AS total_consumption_mu,
    RANK() OVER (ORDER BY SUM(c.consumption_mu) DESC) AS national_rank,
    ROUND((SUM(c.consumption_mu) / (SELECT SUM(consumption_mu) FROM fact_electricity_consumption)) * 100, 2) AS national_share_pct
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY s.state_name, r.region_name
ORDER BY national_rank;

-- ---------------------------------------------------------------------
-- KPI 13: Generation Growth Rate
-- Definition: Annual percentage growth in total utility generation
-- Formula: ((Generation_t - Generation_{t-1}) / Generation_{t-1}) * 100
-- Unit: Percentage (%)
-- ---------------------------------------------------------------------
WITH annual_gen AS (
    SELECT
        fiscal_year,
        SUM(gen_total_generation_mu) AS total_gen_mu
    FROM fact_power_generation
    GROUP BY fiscal_year
)
SELECT
    'KPI 13: Generation Growth Rate' AS kpi_name,
    fiscal_year,
    ROUND(total_gen_mu, 2) AS annual_generation_mu,
    ROUND(total_gen_mu / 1000.0, 3) AS annual_generation_bu,
    LAG(ROUND(total_gen_mu, 2), 1) OVER (ORDER BY fiscal_year) AS prev_year_gen_mu,
    ROUND(
        (total_gen_mu - LAG(total_gen_mu, 1) OVER (ORDER BY fiscal_year)) /
        NULLIF(LAG(total_gen_mu, 1) OVER (ORDER BY fiscal_year), 0) * 100, 2
    ) AS generation_growth_pct,
    '%' AS unit,
    'Reflects macro-economic GDP growth and industrial electrification.' AS limitations
FROM annual_gen
ORDER BY fiscal_year;

-- ---------------------------------------------------------------------
-- KPI 14: Demand-Supply Gap Percentage (National Deficit Rate)
-- Definition: Proportion of required electricity that could not be supplied
-- Formula: (SUM(Energy Deficit) / SUM(Energy Requirement)) * 100
-- Unit: Percentage (%)
-- ---------------------------------------------------------------------
SELECT
    'KPI 14: Demand-Supply Gap Percentage' AS kpi_name,
    fiscal_year,
    ROUND(SUM(energy_requirement_mu), 2) AS total_requirement_mu,
    ROUND(SUM(energy_supplied_mu), 2) AS total_supplied_mu,
    ROUND(SUM(energy_deficit_mu), 2) AS total_deficit_mu,
    ROUND((SUM(energy_deficit_mu) / NULLIF(SUM(energy_requirement_mu), 0)) * 100, 3) AS national_deficit_pct,
    '%' AS unit,
    'Minimal national gap (<0.5%) indicates high grid self-sufficiency.' AS limitations
FROM fact_electricity_demand
GROUP BY fiscal_year
ORDER BY fiscal_year;
