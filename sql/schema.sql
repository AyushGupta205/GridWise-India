-- =====================================================================
-- GridWise India: Electricity Consumption, Demand & Energy Performance
-- Database Schema: PostgreSQL 14+ / ANSI SQL Compatible
-- Star Schema with Normalized Dimensions and Fact Tables
-- =====================================================================

-- Drop existing views and tables if rebuilding
DROP VIEW IF EXISTS view_state_monthly_kpis CASCADE;
DROP VIEW IF EXISTS view_regional_supply_demand_summary CASCADE;
DROP VIEW IF EXISTS view_national_energy_mix_trends CASCADE;

DROP TABLE IF EXISTS fact_power_plants CASCADE;
DROP TABLE IF EXISTS fact_installed_capacity CASCADE;
DROP TABLE IF EXISTS fact_electricity_demand CASCADE;
DROP TABLE IF EXISTS fact_power_generation CASCADE;
DROP TABLE IF EXISTS fact_electricity_consumption CASCADE;

DROP TABLE IF EXISTS dim_energy_source CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_state CASCADE;
DROP TABLE IF EXISTS dim_region CASCADE;

-- ---------------------------------------------------------------------
-- 1. DIMENSION TABLES
-- ---------------------------------------------------------------------

-- Region Dimension
CREATE TABLE dim_region (
    region_code VARCHAR(10) PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL,
    description TEXT
);

-- State Dimension
CREATE TABLE dim_state (
    state_id SERIAL PRIMARY KEY,
    state_name VARCHAR(100) UNIQUE NOT NULL,
    region_code VARCHAR(10) NOT NULL REFERENCES dim_region(region_code) ON DELETE RESTRICT,
    latitude NUMERIC(9, 6) CHECK (latitude BETWEEN 6.0 AND 38.0),
    longitude NUMERIC(9, 6) CHECK (longitude BETWEEN 68.0 AND 98.0)
);

CREATE INDEX idx_state_region ON dim_state(region_code);

-- Date Dimension
CREATE TABLE dim_date (
    date_id DATE PRIMARY KEY,
    year INT NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    month INT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name VARCHAR(20) NOT NULL,
    day INT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week VARCHAR(20) NOT NULL,
    is_weekend SMALLINT NOT NULL CHECK (is_weekend IN (0, 1)),
    fiscal_year VARCHAR(20) NOT NULL,
    fiscal_quarter VARCHAR(10) NOT NULL CHECK (fiscal_quarter IN ('Q1', 'Q2', 'Q3', 'Q4'))
);

CREATE INDEX idx_date_fy ON dim_date(fiscal_year);
CREATE INDEX idx_date_ym ON dim_date(year, month);

-- Energy Source Dimension
CREATE TABLE dim_energy_source (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(50) UNIQUE NOT NULL,
    source_category VARCHAR(30) NOT NULL CHECK (source_category IN ('Fossil', 'Nuclear', 'Hydro', 'Renewable')),
    is_renewable SMALLINT NOT NULL CHECK (is_renewable IN (0, 1)),
    is_clean SMALLINT NOT NULL CHECK (is_clean IN (0, 1))
);

-- ---------------------------------------------------------------------
-- 2. FACT TABLES
-- ---------------------------------------------------------------------

-- Daily State Electricity Consumption Fact Table (MU)
CREATE TABLE fact_electricity_consumption (
    consumption_id BIGSERIAL PRIMARY KEY,
    date_id DATE NOT NULL REFERENCES dim_date(date_id) ON DELETE RESTRICT,
    state_id INT NOT NULL REFERENCES dim_state(state_id) ON DELETE RESTRICT,
    consumption_mu NUMERIC(10, 2) NOT NULL CHECK (consumption_mu >= 0.0),
    CONSTRAINT uq_state_date UNIQUE (state_id, date_id)
);

CREATE INDEX idx_cons_date ON fact_electricity_consumption(date_id);
CREATE INDEX idx_cons_state ON fact_electricity_consumption(state_id);
CREATE INDEX idx_cons_state_date ON fact_electricity_consumption(state_id, date_id);

-- Monthly All-India Power Generation by Fuel Type Fact Table (MU)
CREATE TABLE fact_power_generation (
    generation_id SERIAL PRIMARY KEY,
    date_id DATE NOT NULL,
    fiscal_year VARCHAR(20) NOT NULL,
    gen_thermal_coal_mu NUMERIC(12, 2) NOT NULL CHECK (gen_thermal_coal_mu >= 0),
    gen_thermal_gas_mu NUMERIC(12, 2) NOT NULL CHECK (gen_thermal_gas_mu >= 0),
    gen_thermal_lignite_diesel_mu NUMERIC(12, 2) NOT NULL CHECK (gen_thermal_lignite_diesel_mu >= 0),
    gen_nuclear_mu NUMERIC(12, 2) NOT NULL CHECK (gen_nuclear_mu >= 0),
    gen_hydro_mu NUMERIC(12, 2) NOT NULL CHECK (gen_hydro_mu >= 0),
    gen_solar_mu NUMERIC(12, 2) NOT NULL CHECK (gen_solar_mu >= 0),
    gen_wind_mu NUMERIC(12, 2) NOT NULL CHECK (gen_wind_mu >= 0),
    gen_other_res_mu NUMERIC(12, 2) NOT NULL CHECK (gen_other_res_mu >= 0),
    gen_total_thermal_mu NUMERIC(12, 2) NOT NULL,
    gen_total_res_mu NUMERIC(12, 2) NOT NULL,
    gen_total_generation_mu NUMERIC(12, 2) NOT NULL CHECK (gen_total_generation_mu > 0),
    gen_total_generation_bu NUMERIC(12, 3) NOT NULL,
    renewable_share_pct NUMERIC(6, 2) NOT NULL,
    clean_energy_share_pct NUMERIC(6, 2) NOT NULL
);

CREATE INDEX idx_gen_fy ON fact_power_generation(fiscal_year);
CREATE INDEX idx_gen_date ON fact_power_generation(date_id);

-- State Power Supply Position & Peak Demand Fact Table
CREATE TABLE fact_electricity_demand (
    demand_id SERIAL PRIMARY KEY,
    state_id INT NOT NULL REFERENCES dim_state(state_id) ON DELETE RESTRICT,
    fiscal_year VARCHAR(20) NOT NULL,
    energy_requirement_mu NUMERIC(12, 2) NOT NULL CHECK (energy_requirement_mu >= 0),
    energy_supplied_mu NUMERIC(12, 2) NOT NULL CHECK (energy_supplied_mu >= 0),
    energy_deficit_mu NUMERIC(12, 2) NOT NULL CHECK (energy_deficit_mu >= 0),
    energy_deficit_pct NUMERIC(6, 2) NOT NULL CHECK (energy_deficit_pct >= 0),
    peak_demand_mw NUMERIC(12, 2) NOT NULL CHECK (peak_demand_mw >= 0),
    peak_met_mw NUMERIC(12, 2) NOT NULL CHECK (peak_met_mw >= 0),
    peak_deficit_mw NUMERIC(12, 2) NOT NULL CHECK (peak_deficit_mw >= 0),
    peak_deficit_pct NUMERIC(6, 2) NOT NULL CHECK (peak_deficit_pct >= 0),
    CONSTRAINT uq_state_fy UNIQUE (state_id, fiscal_year)
);

CREATE INDEX idx_demand_state ON fact_electricity_demand(state_id);
CREATE INDEX idx_demand_fy ON fact_electricity_demand(fiscal_year);

-- Installed Capacity Fact Table (MW)
CREATE TABLE fact_installed_capacity (
    capacity_id SERIAL PRIMARY KEY,
    as_on_date DATE NOT NULL,
    fiscal_year VARCHAR(20) NOT NULL,
    fuel_source VARCHAR(50) NOT NULL,
    sector VARCHAR(30) NOT NULL,
    capacity_mw NUMERIC(12, 2) NOT NULL CHECK (capacity_mw >= 0),
    energy_type VARCHAR(30) NOT NULL CHECK (energy_type IN ('Renewable', 'Conventional')),
    capacity_share_pct NUMERIC(6, 2) NOT NULL
);

CREATE INDEX idx_cap_fy ON fact_installed_capacity(fiscal_year);
CREATE INDEX idx_cap_fuel ON fact_installed_capacity(fuel_source);

-- Major Power Generating Plants Registry Fact Table
CREATE TABLE fact_power_plants (
    plant_id SERIAL PRIMARY KEY,
    plant_name VARCHAR(150) NOT NULL,
    capacity_mw NUMERIC(10, 2) NOT NULL CHECK (capacity_mw > 0),
    primary_fuel VARCHAR(50) NOT NULL,
    fuel_category VARCHAR(50) NOT NULL,
    commissioning_year NUMERIC(4, 0),
    latitude NUMERIC(9, 6),
    longitude NUMERIC(9, 6),
    owner VARCHAR(150)
);

CREATE INDEX idx_plants_fuel ON fact_power_plants(primary_fuel);
CREATE INDEX idx_plants_cat ON fact_power_plants(fuel_category);

-- ---------------------------------------------------------------------
-- 3. ANALYTICAL BUSINESS VIEWS
-- ---------------------------------------------------------------------

-- View: State Monthly Consumption & Growth KPIs
CREATE OR REPLACE VIEW view_state_monthly_kpis AS
SELECT
    d.year,
    d.month,
    d.month_name,
    d.fiscal_year,
    s.state_name,
    r.region_name,
    COUNT(c.consumption_id) AS recorded_days,
    ROUND(SUM(c.consumption_mu), 2) AS monthly_consumption_mu,
    ROUND(AVG(c.consumption_mu), 2) AS avg_daily_consumption_mu,
    ROUND(MAX(c.consumption_mu), 2) AS max_daily_consumption_mu,
    ROUND(MIN(c.consumption_mu), 2) AS min_daily_consumption_mu
FROM fact_electricity_consumption c
JOIN dim_state s ON c.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
JOIN dim_date d ON c.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name, d.fiscal_year, s.state_name, r.region_name;

-- View: Regional Supply-Demand Performance
CREATE OR REPLACE VIEW view_regional_supply_demand_summary AS
SELECT
    r.region_name,
    r.region_code,
    ed.fiscal_year,
    ROUND(SUM(ed.energy_requirement_mu), 2) AS total_requirement_mu,
    ROUND(SUM(ed.energy_supplied_mu), 2) AS total_supplied_mu,
    ROUND(SUM(ed.energy_deficit_mu), 2) AS total_deficit_mu,
    ROUND((SUM(ed.energy_deficit_mu) / NULLIF(SUM(ed.energy_requirement_mu), 0)) * 100, 2) AS regional_deficit_pct,
    ROUND(MAX(ed.peak_demand_mw), 2) AS max_peak_demand_mw,
    ROUND(MAX(ed.peak_met_mw), 2) AS max_peak_met_mw
FROM fact_electricity_demand ed
JOIN dim_state s ON ed.state_id = s.state_id
JOIN dim_region r ON s.region_code = r.region_code
GROUP BY r.region_name, r.region_code, ed.fiscal_year;

-- View: National Generation Mix Trends
CREATE OR REPLACE VIEW view_national_energy_mix_trends AS
SELECT
    fiscal_year,
    COUNT(generation_id) AS months_count,
    ROUND(SUM(gen_thermal_coal_mu), 2) AS coal_generation_mu,
    ROUND(SUM(gen_thermal_gas_mu + gen_thermal_lignite_diesel_mu), 2) AS other_thermal_mu,
    ROUND(SUM(gen_nuclear_mu), 2) AS nuclear_generation_mu,
    ROUND(SUM(gen_hydro_mu), 2) AS hydro_generation_mu,
    ROUND(SUM(gen_solar_mu), 2) AS solar_generation_mu,
    ROUND(SUM(gen_wind_mu), 2) AS wind_generation_mu,
    ROUND(SUM(gen_total_res_mu), 2) AS total_res_mu,
    ROUND(SUM(gen_total_generation_mu), 2) AS total_generation_mu,
    ROUND(SUM(gen_total_generation_bu), 3) AS total_generation_bu,
    ROUND((SUM(gen_total_res_mu) / NULLIF(SUM(gen_total_generation_mu), 0)) * 100, 2) AS res_share_pct,
    ROUND((SUM(gen_total_res_mu + gen_hydro_mu + gen_nuclear_mu) / NULLIF(SUM(gen_total_generation_mu), 0)) * 100, 2) AS clean_energy_share_pct
FROM fact_power_generation
GROUP BY fiscal_year;
