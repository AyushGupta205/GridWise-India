-- =====================================================================
-- GridWise India: Data Validation & Integrity SQL Test Suite
-- Checks schema constraints, referential integrity, null values, and bounds
-- =====================================================================

-- 1. Verify record counts across all dimensional and fact tables
SELECT 'dim_region' AS table_name, COUNT(*) AS row_count FROM dim_region
UNION ALL
SELECT 'dim_state', COUNT(*) FROM dim_state
UNION ALL
SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL
SELECT 'dim_energy_source', COUNT(*) FROM dim_energy_source
UNION ALL
SELECT 'fact_electricity_consumption', COUNT(*) FROM fact_electricity_consumption
UNION ALL
SELECT 'fact_power_generation', COUNT(*) FROM fact_power_generation
UNION ALL
SELECT 'fact_electricity_demand', COUNT(*) FROM fact_electricity_demand
UNION ALL
SELECT 'fact_installed_capacity', COUNT(*) FROM fact_installed_capacity
UNION ALL
SELECT 'fact_power_plants', COUNT(*) FROM fact_power_plants;

-- 2. Referential Integrity Check: Consumption records without matching dim_state
SELECT c.state_id, COUNT(*) AS orphaned_records
FROM fact_electricity_consumption c
LEFT JOIN dim_state s ON c.state_id = s.state_id
WHERE s.state_id IS NULL
GROUP BY c.state_id;

-- 3. Referential Integrity Check: Consumption records without matching dim_date
SELECT c.date_id, COUNT(*) AS orphaned_records
FROM fact_electricity_consumption c
LEFT JOIN dim_date d ON c.date_id = d.date_id
WHERE d.date_id IS NULL
GROUP BY c.date_id;

-- 4. Check for duplicate (state_id, date_id) pairs in consumption
SELECT state_id, date_id, COUNT(*) AS occurrence_count
FROM fact_electricity_consumption
GROUP BY state_id, date_id
HAVING COUNT(*) > 1;

-- 5. Physical Range Check: Negative or implausible consumption values (> 5,000 MU/day)
SELECT COUNT(*) AS anomalous_consumption_count
FROM fact_electricity_consumption
WHERE consumption_mu < 0.0 OR consumption_mu > 5000.0;

-- 6. Energy Balance Validation: Check difference between generation sum and reported total
SELECT
    date_id,
    fiscal_year,
    gen_total_generation_mu,
    ROUND(gen_thermal_coal_mu + gen_thermal_gas_mu + gen_thermal_lignite_diesel_mu +
          gen_nuclear_mu + gen_hydro_mu + gen_solar_mu + gen_wind_mu + gen_other_res_mu, 2) AS computed_sum,
    ROUND(ABS(gen_total_generation_mu -
        (gen_thermal_coal_mu + gen_thermal_gas_mu + gen_thermal_lignite_diesel_mu +
         gen_nuclear_mu + gen_hydro_mu + gen_solar_mu + gen_wind_mu + gen_other_res_mu)), 4) AS discrepancy_mu
FROM fact_power_generation
WHERE ABS(gen_total_generation_mu -
        (gen_thermal_coal_mu + gen_thermal_gas_mu + gen_thermal_lignite_diesel_mu +
         gen_nuclear_mu + gen_hydro_mu + gen_solar_mu + gen_wind_mu + gen_other_res_mu)) > 0.05;

-- 7. Power Supply Deficit Consistency: Ensure deficit = Requirement - Supplied
SELECT COUNT(*) AS deficit_inconsistency_count
FROM fact_electricity_demand
WHERE ABS(energy_deficit_mu - (energy_requirement_mu - energy_supplied_mu)) > 0.05;

-- 8. Verify distinct states across regions
SELECT r.region_code, r.region_name, COUNT(s.state_id) AS total_states
FROM dim_region r
JOIN dim_state s ON r.region_code = s.region_code
GROUP BY r.region_code, r.region_name
ORDER BY total_states DESC;
