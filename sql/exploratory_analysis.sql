-- =====================================================================
-- GridWise India: Exploratory Data Analysis (EDA) SQL Queries
-- Basic and intermediate analytical queries covering consumption,
-- generation, regional patterns, and capacity mix
-- =====================================================================

-- Query 1: Overall Summary of Electricity Consumption by State
SELECT
    s.state_name,
    r.region_code,
    r.region_name,
    COUNT(c.consumption_id) AS total_recorded_days,
    ROUND(SUM(c.consumption_mu), 2) AS total_consumption_mu,
    ROUND(AVG(c.consumption_mu), 2) AS avg_daily_consumption_mu,
    ROUND(MIN(c.consumption_mu), 2) AS min_daily_consumption_mu,
    ROUND(MAX(c.consumption_mu), 2) AS max_daily_consumption_mu
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY s.state_name, r.region_code, r.region_name
ORDER BY total_consumption_mu DESC;

-- Query 2: Top 10 States with the Highest Total Electricity Consumption
SELECT
    s.state_name,
    r.region_name,
    ROUND(SUM(c.consumption_mu), 2) AS total_consumption_mu,
    ROUND(AVG(c.consumption_mu), 2) AS avg_daily_consumption_mu,
    ROUND((SUM(c.consumption_mu) / (SELECT SUM(consumption_mu) FROM fact_electricity_consumption)) * 100, 2) AS national_share_pct
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY s.state_name, r.region_name
ORDER BY total_consumption_mu DESC
LIMIT 10;

-- Query 3: Bottom 10 States/UTs with the Lowest Total Electricity Consumption
SELECT
    s.state_name,
    r.region_name,
    ROUND(SUM(c.consumption_mu), 2) AS total_consumption_mu,
    ROUND(AVG(c.consumption_mu), 2) AS avg_daily_consumption_mu,
    ROUND((SUM(c.consumption_mu) / (SELECT SUM(consumption_mu) FROM fact_electricity_consumption)) * 100, 4) AS national_share_pct
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY s.state_name, r.region_name
ORDER BY total_consumption_mu ASC
LIMIT 10;

-- Query 4: Regional Electricity Consumption Breakdown and Regional Share
SELECT
    r.region_code,
    r.region_name,
    COUNT(DISTINCT s.state_id) AS states_count,
    ROUND(SUM(c.consumption_mu), 2) AS total_regional_consumption_mu,
    ROUND(AVG(c.consumption_mu), 2) AS avg_daily_consumption_per_state_mu,
    ROUND((SUM(c.consumption_mu) / (SELECT SUM(consumption_mu) FROM fact_electricity_consumption)) * 100, 2) AS regional_share_pct
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY r.region_code, r.region_name
ORDER BY total_regional_consumption_mu DESC;

-- Query 5: National Monthly Electricity Consumption Patterns and Weekend Differences
SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(SUM(c.consumption_mu), 2) AS national_monthly_consumption_mu,
    ROUND(AVG(CASE WHEN d.is_weekend = 0 THEN c.consumption_mu END), 2) AS avg_weekday_consumption_mu,
    ROUND(AVG(CASE WHEN d.is_weekend = 1 THEN c.consumption_mu END), 2) AS avg_weekend_consumption_mu,
    ROUND(
        (AVG(CASE WHEN d.is_weekend = 0 THEN c.consumption_mu END) -
         AVG(CASE WHEN d.is_weekend = 1 THEN c.consumption_mu END)) /
        NULLIF(AVG(CASE WHEN d.is_weekend = 0 THEN c.consumption_mu END), 0) * 100, 2
    ) AS weekday_to_weekend_drop_pct
FROM fact_electricity_consumption c
JOIN dim_date d ON c.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- Query 6: Annual Electricity Generation by Fuel Source Category (MU and BU)
SELECT
    fiscal_year,
    ROUND(SUM(gen_thermal_coal_mu), 2) AS coal_generation_mu,
    ROUND(SUM(gen_thermal_gas_mu + gen_thermal_lignite_diesel_mu), 2) AS other_thermal_mu,
    ROUND(SUM(gen_nuclear_mu), 2) AS nuclear_mu,
    ROUND(SUM(gen_hydro_mu), 2) AS hydro_mu,
    ROUND(SUM(gen_solar_mu), 2) AS solar_mu,
    ROUND(SUM(gen_wind_mu), 2) AS wind_mu,
    ROUND(SUM(gen_total_res_mu), 2) AS total_res_mu,
    ROUND(SUM(gen_total_generation_mu), 2) AS total_generation_mu,
    ROUND(SUM(gen_total_generation_bu), 3) AS total_generation_bu
FROM fact_power_generation
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- Query 7: Seasonal Generation Breakdown across Calendar Months
SELECT
    CAST(SUBSTR(date_id, 6, 2) AS INT) AS month_number,
    ROUND(AVG(gen_thermal_coal_mu), 2) AS avg_coal_gen_mu,
    ROUND(AVG(gen_hydro_mu), 2) AS avg_hydro_gen_mu,
    ROUND(AVG(gen_solar_mu), 2) AS avg_solar_gen_mu,
    ROUND(AVG(gen_wind_mu), 2) AS avg_wind_gen_mu,
    ROUND(AVG(gen_total_res_mu), 2) AS avg_res_gen_mu,
    ROUND(AVG(gen_total_generation_mu), 2) AS avg_total_gen_mu,
    ROUND(AVG(renewable_share_pct), 2) AS avg_renewable_share_pct
FROM fact_power_generation
GROUP BY CAST(SUBSTR(date_id, 6, 2) AS INT)
ORDER BY month_number;

-- Query 8: Total Installed Generation Capacity Trend by Fuel Source (MW)
SELECT
    fiscal_year,
    fuel_source,
    energy_type,
    ROUND(SUM(capacity_mw), 2) AS total_capacity_mw,
    ROUND(SUM(capacity_mw) / 1000.0, 2) AS total_capacity_gw
FROM fact_installed_capacity
GROUP BY fiscal_year, fuel_source, energy_type
ORDER BY fiscal_year, total_capacity_mw DESC;
