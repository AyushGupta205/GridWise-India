-- =====================================================================
-- GridWise India: Advanced SQL Analytics & Window Functions
-- Demonstrates CTEs, Window Functions (RANK, DENSE_RANK), LAG/LEAD,
-- Running Totals, Moving Averages, and Multi-period Growth Analysis
-- =====================================================================

-- Query 1: State Rankings by Total Consumption within each Grid Region (DENSE_RANK)
WITH regional_consumption AS (
    SELECT
        r.region_name,
        s.state_name,
        ROUND(SUM(c.consumption_mu), 2) AS state_consumption_mu
    FROM fact_electricity_consumption c
    JOIN dim_state s ON c.state_id = s.state_id
    JOIN dim_region r ON s.region_code = r.region_code
    GROUP BY r.region_name, s.state_name
)
SELECT
    region_name,
    state_name,
    state_consumption_mu,
    DENSE_RANK() OVER (PARTITION BY region_name ORDER BY state_consumption_mu DESC) AS regional_rank,
    RANK() OVER (ORDER BY state_consumption_mu DESC) AS national_rank,
    ROUND((state_consumption_mu / SUM(state_consumption_mu) OVER (PARTITION BY region_name)) * 100, 2) AS pct_of_regional_total
FROM regional_consumption
ORDER BY region_name, regional_rank;

-- Query 2: Daily National Consumption with 7-Day & 30-Day Moving Averages
WITH daily_national AS (
    SELECT
        d.date_id,
        d.day_of_week,
        d.fiscal_year,
        ROUND(SUM(c.consumption_mu), 2) AS national_daily_consumption_mu
    FROM fact_electricity_consumption c
    JOIN dim_date d ON c.date_id = d.date_id
    GROUP BY d.date_id, d.day_of_week, d.fiscal_year
)
SELECT
    date_id,
    day_of_week,
    fiscal_year,
    national_daily_consumption_mu,
    ROUND(AVG(national_daily_consumption_mu) OVER (
        ORDER BY date_id
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_7day_mu,
    ROUND(AVG(national_daily_consumption_mu) OVER (
        ORDER BY date_id
        ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_30day_mu
FROM daily_national
ORDER BY date_id;

-- Query 3: Cumulative Running Total of National Electricity Consumption by Fiscal Year
WITH daily_national AS (
    SELECT
        d.date_id,
        d.fiscal_year,
        SUM(c.consumption_mu) AS daily_mu
    FROM fact_electricity_consumption c
    JOIN dim_date d ON c.date_id = d.date_id
    GROUP BY d.date_id, d.fiscal_year
)
SELECT
    date_id,
    fiscal_year,
    ROUND(daily_mu, 2) AS daily_consumption_mu,
    ROUND(SUM(daily_mu) OVER (
        PARTITION BY fiscal_year
        ORDER BY date_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2) AS cumulative_fy_consumption_mu
FROM daily_national
ORDER BY date_id;

-- Query 4: Month-over-Month National Generation Growth using LAG()
WITH monthly_generation AS (
    SELECT
        date_id,
        fiscal_year,
        gen_total_generation_mu,
        gen_total_res_mu,
        renewable_share_pct
    FROM fact_power_generation
)
SELECT
    date_id,
    fiscal_year,
    gen_total_generation_mu,
    LAG(gen_total_generation_mu, 1) OVER (ORDER BY date_id) AS prev_month_gen_mu,
    ROUND(
        (gen_total_generation_mu - LAG(gen_total_generation_mu, 1) OVER (ORDER BY date_id)) /
        NULLIF(LAG(gen_total_generation_mu, 1) OVER (ORDER BY date_id), 0) * 100, 2
    ) AS mom_generation_growth_pct,
    renewable_share_pct,
    ROUND(
        renewable_share_pct - LAG(renewable_share_pct, 1) OVER (ORDER BY date_id), 2
    ) AS mom_res_share_change_pct
FROM monthly_generation
ORDER BY date_id;

-- Query 5: Year-over-Year (YoY) State Energy Requirement and Growth Analysis
WITH state_annual_req AS (
    SELECT
        s.state_name,
        r.region_name,
        ed.fiscal_year,
        ed.energy_requirement_mu,
        ed.energy_supplied_mu,
        ed.energy_deficit_mu,
        ed.energy_deficit_pct
    FROM fact_electricity_demand ed
    JOIN dim_state s ON ed.state_id = s.state_id
    JOIN dim_region r ON s.region_code = r.region_code
)
SELECT
    state_name,
    region_name,
    fiscal_year,
    energy_requirement_mu,
    LAG(energy_requirement_mu, 1) OVER (
        PARTITION BY state_name
        ORDER BY fiscal_year
    ) AS prev_year_requirement_mu,
    ROUND(
        (energy_requirement_mu - LAG(energy_requirement_mu, 1) OVER (PARTITION BY state_name ORDER BY fiscal_year)) /
        NULLIF(LAG(energy_requirement_mu, 1) OVER (PARTITION BY state_name ORDER BY fiscal_year), 0) * 100, 2
    ) AS yoy_requirement_growth_pct,
    energy_deficit_pct
FROM state_annual_req
ORDER BY state_name, fiscal_year;

-- Query 6: Peak Demand Deficit Severity Tiering using CASE Statements
SELECT
    s.state_name,
    r.region_name,
    ed.fiscal_year,
    ed.peak_demand_mw,
    ed.peak_met_mw,
    ed.peak_deficit_mw,
    ed.peak_deficit_pct,
    CASE
        WHEN ed.peak_deficit_pct = 0.0 THEN 'No Deficit (Sufficient)'
        WHEN ed.peak_deficit_pct < 1.0 THEN 'Low Deficit (< 1%)'
        WHEN ed.peak_deficit_pct < 3.0 THEN 'Moderate Deficit (1-3%)'
        ELSE 'High Deficit (> 3%)'
    END AS deficit_severity_tier
FROM fact_electricity_demand ed
JOIN dim_state s ON ed.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
WHERE ed.fiscal_year = '2023-24'
ORDER BY ed.peak_deficit_pct DESC, ed.peak_deficit_mw DESC;

-- Query 7: Renewable Energy Generation Acceleration - First vs Last Year
WITH res_summary AS (
    SELECT
        fiscal_year,
        ROUND(SUM(gen_solar_mu), 2) AS total_solar_mu,
        ROUND(SUM(gen_wind_mu), 2) AS total_wind_mu,
        ROUND(SUM(gen_total_res_mu), 2) AS total_res_mu,
        ROUND(SUM(gen_total_generation_mu), 2) AS total_gen_mu,
        ROUND((SUM(gen_total_res_mu) / SUM(gen_total_generation_mu)) * 100, 2) AS res_percentage
    FROM fact_power_generation
    GROUP BY fiscal_year
)
SELECT
    fiscal_year,
    total_solar_mu,
    total_wind_mu,
    total_res_mu,
    res_percentage,
    ROUND(total_solar_mu - LAG(total_solar_mu, 1) OVER (ORDER BY fiscal_year), 2) AS annual_solar_addition_mu,
    ROUND(total_wind_mu - LAG(total_wind_mu, 1) OVER (ORDER BY fiscal_year), 2) AS annual_wind_addition_mu,
    ROUND(
        (total_res_mu - LAG(total_res_mu, 1) OVER (ORDER BY fiscal_year)) /
        NULLIF(LAG(total_res_mu, 1) OVER (ORDER BY fiscal_year), 0) * 100, 2
    ) AS yoy_res_growth_pct
FROM res_summary
ORDER BY fiscal_year;

-- Query 8: Identification of Power Generation Capacity Concentration (Top 10 Mega Plants)
SELECT
    p.plant_name,
    p.primary_fuel,
    p.fuel_category,
    p.capacity_mw,
    ROUND((p.capacity_mw / (SELECT SUM(capacity_mw) FROM fact_power_plants)) * 100, 2) AS pct_of_tracked_capacity,
    p.owner,
    p.commissioning_year
FROM fact_power_plants p
ORDER BY p.capacity_mw DESC
LIMIT 10;

-- Query 9: Monthly Demand Seasonality Index
WITH monthly_avg AS (
    SELECT
        CAST(SUBSTR(c.date_id, 6, 2) AS INT) AS month_num,
        AVG(c.consumption_mu) AS monthly_avg_consumption
    FROM fact_electricity_consumption c
    GROUP BY CAST(SUBSTR(c.date_id, 6, 2) AS INT)
),
overall_avg AS (
    SELECT AVG(consumption_mu) AS annual_avg_consumption
    FROM fact_electricity_consumption
)
SELECT
    m.month_num,
    ROUND(m.monthly_avg_consumption, 2) AS monthly_mean_mu,
    ROUND(o.annual_avg_consumption, 2) AS overall_mean_mu,
    ROUND((m.monthly_avg_consumption / o.annual_avg_consumption) * 100, 2) AS seasonality_index
FROM monthly_avg m
CROSS JOIN overall_avg o
ORDER BY m.month_num;

-- Query 10: State Volatility Analysis (Standard Deviation & Coefficient of Variation)
SELECT
    s.state_name,
    r.region_name,
    ROUND(AVG(c.consumption_mu), 2) AS mean_consumption_mu,
    ROUND(MAX(c.consumption_mu) - MIN(c.consumption_mu), 2) AS consumption_range_mu,
    ROUND((MAX(c.consumption_mu) - MIN(c.consumption_mu)) / NULLIF(AVG(c.consumption_mu), 0) * 100, 2) AS max_to_mean_swing_pct
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY s.state_name, r.region_name
ORDER BY mean_consumption_mu DESC;
