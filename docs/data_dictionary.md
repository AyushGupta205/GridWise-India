# GridWise India – Complete Data Dictionary

This document details the schema definitions, descriptions, data types, units, and source mappings for all tables in the **GridWise India** analytics warehouse.

---

## 1. Dimensional Tables

### Table: `dim_region`
Stores official regional transmission grid boundaries across India.
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `region_code` | VARCHAR(10) | PRIMARY KEY | Canonical regional acronym (`NR`, `WR`, `SR`, `ER`, `NER`). |
| `region_name` | VARCHAR(50) | NOT NULL | Full descriptive name (e.g., `Northern Region`, `Western Region`). |
| `description` | TEXT | NULLABLE | Geographic and administrative notes. |

### Table: `dim_state`
Catalog of 33 standardized Indian states and union territories.
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `state_id` | INT / SERIAL | PRIMARY KEY | Unique integer identifier for each state/UT. |
| `state_name` | VARCHAR(100) | UNIQUE, NOT NULL | Official canonical state/UT name. |
| `region_code` | VARCHAR(10) | FOREIGN KEY | Reference to `dim_region(region_code)`. |
| `latitude` | NUMERIC(9,6) | CHECK (6.0 to 38.0) | Geographic latitude centroid of the state. |
| `longitude` | NUMERIC(9,6) | CHECK (68.0 to 98.0) | Geographic longitude centroid of the state. |

### Table: `dim_date`
Granular calendar dimension for time intelligence and financial year calculations.
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `date_id` | DATE / VARCHAR(10) | PRIMARY KEY | ISO 8601 calendar date (`YYYY-MM-DD`). |
| `year` | INT | NOT NULL | Calendar year (e.g., `2019`, `2020`). |
| `month` | INT | CHECK (1 to 12) | Calendar month index. |
| `month_name` | VARCHAR(20) | NOT NULL | Full month name (e.g., `January`, `April`). |
| `day` | INT | CHECK (1 to 31) | Day of the month. |
| `day_of_week` | VARCHAR(20) | NOT NULL | Day name (e.g., `Monday`, `Sunday`). |
| `is_weekend` | SMALLINT | CHECK IN (0, 1) | Indicator (`1` = Saturday/Sunday, `0` = Weekday). |
| `fiscal_year` | VARCHAR(20) | NOT NULL | Indian Financial Year (e.g., `2019-20`, `2020-21`). |
| `fiscal_quarter` | VARCHAR(10) | CHECK (Q1..Q4) | Indian Fiscal Quarter (`Q1`: Apr-Jun, `Q4`: Jan-Mar). |

### Table: `dim_energy_source`
Taxonomy of power generation modes.
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `source_id` | INT / SERIAL | PRIMARY KEY | Unique identifier for energy source. |
| `source_name` | VARCHAR(50) | UNIQUE, NOT NULL | Name of energy fuel (e.g., `Thermal Coal`, `Solar`). |
| `source_category`| VARCHAR(30) | NOT NULL | Classification (`Fossil`, `Nuclear`, `Hydro`, `Renewable`). |
| `is_renewable` | SMALLINT | CHECK IN (0, 1) | `1` if renewable, `0` otherwise. |
| `is_clean` | SMALLINT | CHECK IN (0, 1) | `1` if zero-carbon clean energy (RES + Hydro + Nuclear). |

---

## 2. Fact Tables

### Table: `fact_electricity_consumption`
Records daily state grid offtake measured by POSOCO/GRID-INDIA.
| Column | Type | Constraints | Unit | Description |
| :--- | :--- | :--- | :--- | :--- |
| `consumption_id`| BIGINT / SERIAL | PRIMARY KEY | - | Unique record transaction ID. |
| `date_id` | DATE | FOREIGN KEY | - | Date reference. |
| `state_id` | INT | FOREIGN KEY | - | State reference. |
| `consumption_mu`| NUMERIC(10,2) | CHECK >= 0.0 | **MU** | Daily electricity consumption in Million Units ($10^6$ kWh). |

### Table: `fact_power_generation`
Monthly utility-scale electricity generation across India compiled by CEA.
| Column | Type | Constraints | Unit | Description |
| :--- | :--- | :--- | :--- | :--- |
| `generation_id` | INT / SERIAL | PRIMARY KEY | - | Unique record ID. |
| `date_id` | DATE | NOT NULL | - | First day of reporting month. |
| `fiscal_year` | VARCHAR(20) | NOT NULL | - | Financial year. |
| `gen_thermal_coal_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Coal thermal generation. |
| `gen_thermal_gas_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Gas thermal generation. |
| `gen_nuclear_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Nuclear power generation. |
| `gen_hydro_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Large hydro (>25 MW) generation. |
| `gen_solar_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Utility solar PV generation. |
| `gen_wind_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Wind turbine power generation. |
| `gen_total_res_mu` | NUMERIC(12,2) | NOT NULL | **MU** | Total RES generation (Solar + Wind + Other RES). |
| `gen_total_generation_mu` | NUMERIC(12,2) | NOT NULL | **MU** | Gross national generation in Million Units. |
| `gen_total_generation_bu` | NUMERIC(12,3) | NOT NULL | **BU** | Gross national generation in Billion Units ($10^9$ kWh). |
| `renewable_share_pct` | NUMERIC(6,2) | NOT NULL | **%** | Share of RES in total generation. |
| `clean_energy_share_pct`| NUMERIC(6,2) | NOT NULL | **%** | Clean energy share (RES + Hydro + Nuclear). |

### Table: `fact_electricity_demand`
State-wise annual and monthly power supply position, requirements, and peak demand.
| Column | Type | Constraints | Unit | Description |
| :--- | :--- | :--- | :--- | :--- |
| `demand_id` | INT / SERIAL | PRIMARY KEY | - | Unique demand record ID. |
| `state_id` | INT | FOREIGN KEY | - | State reference. |
| `fiscal_year` | VARCHAR(20) | NOT NULL | - | Reporting fiscal year. |
| `energy_requirement_mu`| NUMERIC(12,2) | CHECK >= 0 | **MU** | Unconstrained energy requirement. |
| `energy_supplied_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Energy delivered by utilities. |
| `energy_deficit_mu` | NUMERIC(12,2) | CHECK >= 0 | **MU** | Shortage in Million Units. |
| `energy_deficit_pct` | NUMERIC(6,2) | CHECK >= 0 | **%** | Energy deficit as percentage of requirement. |
| `peak_demand_mw` | NUMERIC(12,2) | CHECK >= 0 | **MW** | Instantaneous peak load demand in Megawatts. |
| `peak_met_mw` | NUMERIC(12,2) | CHECK >= 0 | **MW** | Peak load capacity met by utilities. |
| `peak_deficit_mw` | NUMERIC(12,2) | CHECK >= 0 | **MW** | Unmet peak demand in Megawatts. |
| `peak_deficit_pct` | NUMERIC(6,2) | CHECK >= 0 | **%** | Peak deficit percentage. |

### Table: `fact_installed_capacity`
All-India installed capacity time series by fuel source and sector from CEA.
| Column | Type | Constraints | Unit | Description |
| :--- | :--- | :--- | :--- | :--- |
| `capacity_id` | INT / SERIAL | PRIMARY KEY | - | Record ID. |
| `as_on_date` | DATE | NOT NULL | - | Snapshot date (typically March 31). |
| `fiscal_year` | VARCHAR(20) | NOT NULL | - | Financial year end. |
| `fuel_source` | VARCHAR(50) | NOT NULL | - | Fuel technology. |
| `sector` | VARCHAR(30) | NOT NULL | - | Sector (`Central`, `State`, `Private`, `All`). |
| `capacity_mw` | NUMERIC(12,2) | CHECK >= 0 | **MW** | Installed capacity in Megawatts. |
| `energy_type` | VARCHAR(30) | NOT NULL | - | `Renewable` vs `Conventional`. |
| `capacity_share_pct`| NUMERIC(6,2) | NOT NULL | **%** | Percentage of total capacity. |

### Table: `fact_power_plants`
Registry of 906 major generating stations across India.
| Column | Type | Constraints | Unit | Description |
| :--- | :--- | :--- | :--- | :--- |
| `plant_id` | INT / SERIAL | PRIMARY KEY | - | Unique power plant ID. |
| `plant_name` | VARCHAR(150) | NOT NULL | - | Official plant facility name. |
| `capacity_mw` | NUMERIC(10,2) | CHECK > 0 | **MW** | Nameplate rated capacity in Megawatts. |
| `primary_fuel` | VARCHAR(50) | NOT NULL | - | Primary generation fuel (Coal, Hydro, Solar, etc.). |
| `fuel_category` | VARCHAR(50) | NOT NULL | - | Broad category (`Clean / Renewable` vs `Fossil`). |
| `commissioning_year` | NUMERIC(4,0) | NULLABLE | Year | Initial grid synchronization year. |
| `latitude` | NUMERIC(9,6) | NULLABLE | Degrees | Plant GPS latitude coordinate. |
| `longitude` | NUMERIC(9,6) | NULLABLE | Degrees | Plant GPS longitude coordinate. |
| `owner` | VARCHAR(150) | NULLABLE | - | Utility operator / generating company (GENCO). |
