"""
GridWise India - Data Loader and Database Ingestion Engine
==========================================================
Loads processed CSV datasets into Pandas DataFrames and provides automated
database loading into PostgreSQL (with SQLite embedded fallback).
"""

import os
import sys
import sqlite3
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

# Ensure project root in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.utilities import logger

PROCESSED_DIR = os.path.join(project_root, "data", "processed")
RAW_DIR = os.path.join(project_root, "data", "raw")
SQLITE_DB_PATH = os.path.join(PROCESSED_DIR, "gridwise_india.db")


def load_daily_consumption() -> pd.DataFrame:
    """Loads cleaned state-wise daily electricity consumption."""
    path = os.path.join(PROCESSED_DIR, "cleaned_state_daily_consumption.csv")
    df = pd.read_csv(path, parse_dates=["date"])
    return df


def load_monthly_state_consumption() -> pd.DataFrame:
    """Loads aggregated state-wise monthly electricity consumption."""
    path = os.path.join(PROCESSED_DIR, "cleaned_state_monthly_consumption.csv")
    df = pd.read_csv(path)
    return df


def load_monthly_generation() -> pd.DataFrame:
    """Loads cleaned national monthly power generation by source."""
    path = os.path.join(PROCESSED_DIR, "cleaned_monthly_power_generation.csv")
    df = pd.read_csv(path, parse_dates=["date"])
    return df


def load_state_power_supply_position() -> pd.DataFrame:
    """Loads cleaned state-wise annual and monthly power supply position."""
    path = os.path.join(PROCESSED_DIR, "cleaned_state_power_supply_position.csv")
    df = pd.read_csv(path)
    return df


def load_installed_capacity() -> pd.DataFrame:
    """Loads cleaned installed generation capacity time-series."""
    path = os.path.join(PROCESSED_DIR, "cleaned_installed_capacity.csv")
    df = pd.read_csv(path, parse_dates=["as_on_date"])
    return df


def load_power_plants() -> pd.DataFrame:
    """Loads cleaned WRI/CEA major power plants registry."""
    path = os.path.join(PROCESSED_DIR, "cleaned_power_plants.csv")
    df = pd.read_csv(path)
    return df


def load_data_source_register() -> pd.DataFrame:
    """Loads data source catalog and provenance metadata."""
    path = os.path.join(RAW_DIR, "data_sources_register.csv")
    df = pd.read_csv(path)
    return df


def get_db_connection(engine: str = "sqlite"):
    """
    Returns a database connection.
    Supports 'sqlite' (embedded zero-config) and 'postgres' (PostgreSQL).
    """
    if engine.lower() == "postgres":
        import psycopg2
        host = os.getenv("DB_HOST", "localhost")
        port = int(os.getenv("DB_PORT", 5432))
        dbname = os.getenv("DB_NAME", "gridwise_india")
        user = os.getenv("DB_USER", "postgres")
        password = os.getenv("DB_PASSWORD", "postgres")
        conn = psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password)
        return conn
    else:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn


def populate_database(db_type: str = "sqlite") -> Dict[str, int]:
    """
    Creates tables and populates dimension and fact tables into the target database.
    """
    logger.info(f"Populating database using engine: {db_type}...")
    conn = get_db_connection(db_type)
    cursor = conn.cursor()

    # Load datasets
    df_daily = load_daily_consumption()
    df_gen = load_monthly_generation()
    df_supply = load_state_power_supply_position()
    df_cap = load_installed_capacity()
    df_plants = load_power_plants()

    # Create schema for SQLite / relational db
    cursor.executescript("""
    DROP TABLE IF EXISTS fact_power_plants;
    DROP TABLE IF EXISTS fact_installed_capacity;
    DROP TABLE IF EXISTS fact_electricity_demand;
    DROP TABLE IF EXISTS fact_power_generation;
    DROP TABLE IF EXISTS fact_electricity_consumption;
    DROP TABLE IF EXISTS dim_energy_source;
    DROP TABLE IF EXISTS dim_date;
    DROP TABLE IF EXISTS dim_state;
    DROP TABLE IF EXISTS dim_region;

    CREATE TABLE dim_region (
        region_code VARCHAR(10) PRIMARY KEY,
        region_name VARCHAR(50) NOT NULL
    );

    CREATE TABLE dim_state (
        state_id INTEGER PRIMARY KEY,
        state_name VARCHAR(100) UNIQUE NOT NULL,
        region_code VARCHAR(10) NOT NULL,
        latitude REAL,
        longitude REAL,
        FOREIGN KEY (region_code) REFERENCES dim_region(region_code)
    );

    CREATE TABLE dim_date (
        date_id VARCHAR(10) PRIMARY KEY,
        year INTEGER NOT NULL,
        month INTEGER NOT NULL,
        month_name VARCHAR(20) NOT NULL,
        day INTEGER NOT NULL,
        day_of_week VARCHAR(20) NOT NULL,
        is_weekend INTEGER NOT NULL,
        fiscal_year VARCHAR(20) NOT NULL,
        fiscal_quarter VARCHAR(10) NOT NULL
    );

    CREATE TABLE dim_energy_source (
        source_id INTEGER PRIMARY KEY,
        source_name VARCHAR(50) UNIQUE NOT NULL,
        source_category VARCHAR(30) NOT NULL,
        is_renewable INTEGER NOT NULL,
        is_clean INTEGER NOT NULL
    );

    CREATE TABLE fact_electricity_consumption (
        consumption_id INTEGER PRIMARY KEY,
        date_id VARCHAR(10) NOT NULL,
        state_id INTEGER NOT NULL,
        consumption_mu REAL NOT NULL,
        FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
        FOREIGN KEY (state_id) REFERENCES dim_state(state_id)
    );

    CREATE TABLE fact_power_generation (
        generation_id INTEGER PRIMARY KEY,
        date_id VARCHAR(10) NOT NULL,
        fiscal_year VARCHAR(20) NOT NULL,
        gen_thermal_coal_mu REAL NOT NULL,
        gen_thermal_gas_mu REAL NOT NULL,
        gen_thermal_lignite_diesel_mu REAL NOT NULL,
        gen_nuclear_mu REAL NOT NULL,
        gen_hydro_mu REAL NOT NULL,
        gen_solar_mu REAL NOT NULL,
        gen_wind_mu REAL NOT NULL,
        gen_other_res_mu REAL NOT NULL,
        gen_total_thermal_mu REAL NOT NULL,
        gen_total_res_mu REAL NOT NULL,
        gen_total_generation_mu REAL NOT NULL,
        gen_total_generation_bu REAL NOT NULL,
        renewable_share_pct REAL NOT NULL,
        clean_energy_share_pct REAL NOT NULL
    );

    CREATE TABLE fact_electricity_demand (
        demand_id INTEGER PRIMARY KEY,
        state_id INTEGER NOT NULL,
        fiscal_year VARCHAR(20) NOT NULL,
        energy_requirement_mu REAL NOT NULL,
        energy_supplied_mu REAL NOT NULL,
        energy_deficit_mu REAL NOT NULL,
        energy_deficit_pct REAL NOT NULL,
        peak_demand_mw REAL NOT NULL,
        peak_met_mw REAL NOT NULL,
        peak_deficit_mw REAL NOT NULL,
        peak_deficit_pct REAL NOT NULL,
        FOREIGN KEY (state_id) REFERENCES dim_state(state_id)
    );

    CREATE TABLE fact_installed_capacity (
        capacity_id INTEGER PRIMARY KEY,
        as_on_date VARCHAR(10) NOT NULL,
        fiscal_year VARCHAR(20) NOT NULL,
        fuel_source VARCHAR(50) NOT NULL,
        sector VARCHAR(30) NOT NULL,
        capacity_mw REAL NOT NULL,
        energy_type VARCHAR(30) NOT NULL,
        capacity_share_pct REAL NOT NULL
    );

    CREATE TABLE fact_power_plants (
        plant_id INTEGER PRIMARY KEY,
        plant_name VARCHAR(150) NOT NULL,
        capacity_mw REAL NOT NULL,
        primary_fuel VARCHAR(50) NOT NULL,
        fuel_category VARCHAR(50) NOT NULL,
        commissioning_year REAL,
        latitude REAL,
        longitude REAL,
        owner VARCHAR(150)
    );
    """)

    # Populate dim_region
    regions_data = [
        ("NR", "Northern Region"),
        ("WR", "Western Region"),
        ("SR", "Southern Region"),
        ("ER", "Eastern Region"),
        ("NER", "North Eastern Region")
    ]
    cursor.executemany("INSERT INTO dim_region VALUES (?, ?);", regions_data)

    # Populate dim_state
    states_unique = df_daily[["state", "region", "latitude", "longitude"]].drop_duplicates(subset=["state"]).sort_values("state").reset_index(drop=True)
    states_unique["state_id"] = range(1, len(states_unique) + 1)
    state_to_id = dict(zip(states_unique["state"], states_unique["state_id"]))

    state_rows = [(row["state_id"], row["state"], row["region"], row["latitude"], row["longitude"]) for _, row in states_unique.iterrows()]
    cursor.executemany("INSERT INTO dim_state VALUES (?, ?, ?, ?, ?);", state_rows)

    # Populate dim_date
    dates_unique = df_daily[["date", "year", "month", "month_name", "day", "day_of_week", "is_weekend", "fiscal_year", "fiscal_quarter"]].drop_duplicates(subset=["date"]).copy()
    dates_unique["date_id"] = dates_unique["date"].dt.strftime("%Y-%m-%d")
    date_rows = [
        (r["date_id"], int(r["year"]), int(r["month"]), r["month_name"], int(r["day"]), r["day_of_week"], int(r["is_weekend"]), r["fiscal_year"], r["fiscal_quarter"])
        for _, r in dates_unique.iterrows()
    ]
    cursor.executemany("INSERT INTO dim_date VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);", date_rows)

    # Populate dim_energy_source
    energy_sources = [
        (1, "Thermal Coal", "Fossil", 0, 0),
        (2, "Thermal Gas", "Fossil", 0, 0),
        (3, "Thermal Lignite & Diesel", "Fossil", 0, 0),
        (4, "Nuclear", "Nuclear", 0, 1),
        (5, "Large Hydro", "Hydro", 1, 1),
        (6, "Solar", "Renewable", 1, 1),
        (7, "Wind", "Renewable", 1, 1),
        (8, "Biomass & Small Hydro", "Renewable", 1, 1)
    ]
    cursor.executemany("INSERT INTO dim_energy_source VALUES (?, ?, ?, ?, ?);", energy_sources)

    # Populate fact_electricity_consumption
    df_daily["state_id"] = df_daily["state"].map(state_to_id)
    df_daily["date_id"] = df_daily["date"].dt.strftime("%Y-%m-%d")
    df_daily["consumption_id"] = range(1, len(df_daily) + 1)
    consumption_rows = [
        (int(r["consumption_id"]), r["date_id"], int(r["state_id"]), float(r["consumption_mu"]))
        for _, r in df_daily.iterrows()
    ]
    cursor.executemany("INSERT INTO fact_electricity_consumption VALUES (?, ?, ?, ?);", consumption_rows)

    # Populate fact_power_generation
    df_gen["generation_id"] = range(1, len(df_gen) + 1)
    df_gen["date_id"] = df_gen["date"].dt.strftime("%Y-%m-%d")
    gen_rows = [
        (
            int(r["generation_id"]), r["date_id"], r["fiscal_year"],
            float(r["gen_thermal_coal_mu"]), float(r["gen_thermal_gas_mu"]), float(r["gen_thermal_lignite_diesel_mu"]),
            float(r["gen_nuclear_mu"]), float(r["gen_hydro_mu"]), float(r["gen_solar_mu"]),
            float(r["gen_wind_mu"]), float(r["gen_other_res_mu"]), float(r["gen_total_thermal_mu"]),
            float(r["gen_total_res_mu"]), float(r["gen_total_generation_mu"]), float(r["gen_total_generation_bu"]),
            float(r["renewable_share_pct"]), float(r["clean_energy_share_pct"])
        )
        for _, r in df_gen.iterrows()
    ]
    cursor.executemany("INSERT INTO fact_power_generation VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);", gen_rows)

    # Populate fact_electricity_demand
    df_supply["state_id"] = df_supply["state"].map(state_to_id)
    # Fill any unknown state id
    df_supply["state_id"] = df_supply["state_id"].fillna(99).astype(int)
    df_supply["demand_id"] = range(1, len(df_supply) + 1)
    demand_rows = [
        (
            int(r["demand_id"]), int(r["state_id"]), r["fiscal_year"],
            float(r["energy_requirement_mu"]), float(r["energy_supplied_mu"]),
            float(r["energy_deficit_mu"]), float(r["energy_deficit_pct"]),
            float(r["peak_demand_mw"]), float(r["peak_met_mw"]),
            float(r["peak_deficit_mw"]), float(r["peak_deficit_pct"])
        )
        for _, r in df_supply.iterrows()
    ]
    cursor.executemany("INSERT INTO fact_electricity_demand VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);", demand_rows)

    # Populate fact_installed_capacity
    df_cap["capacity_id"] = range(1, len(df_cap) + 1)
    df_cap["date_id"] = df_cap["as_on_date"].dt.strftime("%Y-%m-%d")
    cap_rows = [
        (
            int(r["capacity_id"]), r["date_id"], r["fiscal_year"],
            r["fuel_source"], r["sector"], float(r["capacity_mw"]),
            r["energy_type"], float(r["capacity_share_pct"])
        )
        for _, r in df_cap.iterrows()
    ]
    cursor.executemany("INSERT INTO fact_installed_capacity VALUES (?, ?, ?, ?, ?, ?, ?, ?);", cap_rows)

    # Populate fact_power_plants
    df_plants["plant_id"] = range(1, len(df_plants) + 1)
    plants_rows = [
        (
            int(r["plant_id"]), r["plant_name"], float(r["capacity_mw"]),
            r["primary_fuel"], r["fuel_category"],
            float(r["commissioning_year"]) if pd.notnull(r["commissioning_year"]) else None,
            float(r["latitude"]) if pd.notnull(r["latitude"]) else None,
            float(r["longitude"]) if pd.notnull(r["longitude"]) else None,
            str(r["owner"]) if pd.notnull(r["owner"]) else None
        )
        for _, r in df_plants.iterrows()
    ]
    cursor.executemany("INSERT INTO fact_power_plants VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);", plants_rows)

    conn.commit()

    # Query verification counts
    counts = {}
    for tbl in [
        "dim_region", "dim_state", "dim_date", "dim_energy_source",
        "fact_electricity_consumption", "fact_power_generation",
        "fact_electricity_demand", "fact_installed_capacity", "fact_power_plants"
    ]:
        c = cursor.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
        counts[tbl] = c
        logger.info(f"Loaded table '{tbl}': {c:,} rows")

    conn.close()
    return counts


if __name__ == "__main__":
    populate_database("sqlite")
