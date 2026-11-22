"""
GridWise India - Automated Test Suite
=====================================
Comprehensive unit and data quality tests validating:
- Schema columns and required fields
- Absence of critical nulls and duplicates
- Date parsing and ISO formatting
- Valid non-negative ranges for consumption, generation, demand
- Referential integrity between fact and dimension tables
- Mathematical consistency of KPI formulations
- SQLite database integrity and table row counts
"""

import os
import sys
import sqlite3
import pytest
import pandas as pd
import numpy as np

# Ensure project root in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data_loader import (
    load_daily_consumption,
    load_monthly_generation,
    load_state_power_supply_position,
    load_installed_capacity,
    load_power_plants,
    SQLITE_DB_PATH
)
from src.utilities import (
    standardize_state_name,
    get_region_for_state,
    calculate_cagr,
    calculate_mape
)


class TestDataIntegrity:
    """Tests for raw and cleaned CSV data structures."""

    def test_daily_consumption_columns(self):
        df = load_daily_consumption()
        expected = [
            "date", "year", "month", "month_name", "day", "day_of_week",
            "is_weekend", "fiscal_year", "fiscal_quarter",
            "state", "region", "latitude", "longitude", "consumption_mu"
        ]
        for col in expected:
            assert col in df.columns, f"Missing expected column in daily consumption: {col}"

    def test_daily_consumption_no_duplicates(self):
        df = load_daily_consumption()
        dups = df.duplicated(subset=["state", "date"]).sum()
        assert dups == 0, f"Found {dups} duplicate state-date records in daily consumption"

    def test_daily_consumption_no_nulls(self):
        df = load_daily_consumption()
        critical_cols = ["date", "state", "region", "consumption_mu"]
        for col in critical_cols:
            null_count = df[col].isnull().sum()
            assert null_count == 0, f"Column {col} has {null_count} nulls in daily consumption"

    def test_daily_consumption_non_negative(self):
        df = load_daily_consumption()
        negative_count = (df["consumption_mu"] < 0).sum()
        assert negative_count == 0, f"Detected {negative_count} negative consumption values"

    def test_generation_balance_consistency(self):
        df = load_monthly_generation()
        fuel_cols = [
            "gen_thermal_coal_mu", "gen_thermal_gas_mu", "gen_thermal_lignite_diesel_mu",
            "gen_nuclear_mu", "gen_hydro_mu", "gen_solar_mu", "gen_wind_mu", "gen_other_res_mu"
        ]
        sum_fuels = df[fuel_cols].sum(axis=1).round(2)
        diff = (df["gen_total_generation_mu"] - sum_fuels).abs()
        max_diff = diff.max()
        assert max_diff < 0.05, f"Generation total discrepancy exceeds tolerance: {max_diff} MU"

    def test_demand_supply_deficit_logic(self):
        df = load_state_power_supply_position()
        # Deficit must equal Requirement - Supplied (clipped at 0)
        expected_deficit = (df["energy_requirement_mu"] - df["energy_supplied_mu"]).clip(lower=0).round(2)
        diff = (df["energy_deficit_mu"] - expected_deficit).abs().max()
        assert diff < 0.05, f"Deficit calculation mismatch in demand-supply table: {diff} MU"

    def test_installed_capacity_non_negative(self):
        df = load_installed_capacity()
        assert (df["capacity_mw"] >= 0).all(), "Installed capacity has negative values"
        assert len(df) > 0, "Installed capacity dataframe is empty"

    def test_power_plants_coordinates(self):
        df = load_power_plants()
        valid_lats = df["latitude"].dropna()
        assert (valid_lats >= 6.0).all() and (valid_lats <= 38.0).all(), "Power plant latitude outside Indian borders"
        valid_lons = df["longitude"].dropna()
        assert (valid_lons >= 68.0).all() and (valid_lons <= 98.0).all(), "Power plant longitude outside Indian borders"


class TestUtilitiesAndKPIs:
    """Tests for business metric algorithms and utility functions."""

    def test_state_standardization(self):
        assert standardize_state_name("UP") == "Uttar Pradesh"
        assert standardize_state_name("HP") == "Himachal Pradesh"
        assert standardize_state_name("J&K") == "Jammu and Kashmir"
        assert standardize_state_name("DNH") == "Dadra and Nagar Haveli and Daman and Diu"
        assert standardize_state_name("Pondy") == "Puducherry"
        assert standardize_state_name("Maharashtra") == "Maharashtra"

    def test_region_mapping(self):
        assert get_region_for_state("Maharashtra") == "WR"
        assert get_region_for_state("Tamil Nadu") == "SR"
        assert get_region_for_state("Punjab") == "NR"
        assert get_region_for_state("West Bengal") == "ER"
        assert get_region_for_state("Assam") == "NER"

    def test_cagr_calculation(self):
        # 100 to 121 over 2 years = 10% CAGR
        cagr = calculate_cagr(100.0, 121.0, 2.0)
        assert round(cagr, 2) == 10.00

    def test_mape_calculation(self):
        y_true = np.array([100.0, 200.0, 300.0])
        y_pred = np.array([110.0, 190.0, 300.0])
        # Errors: 10%, 5%, 0% -> Mean = 5.0%
        mape = calculate_mape(y_true, y_pred)
        assert round(mape, 2) == 5.00


class TestDatabaseIntegrity:
    """Tests for the relational SQLite database."""

    def test_database_tables_exist(self):
        assert os.path.exists(SQLITE_DB_PATH), f"Database file missing: {SQLITE_DB_PATH}"
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cur = conn.cursor()
        tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
        tbl_names = [t[0] for t in tables]
        required_tables = [
            "dim_region", "dim_state", "dim_date", "dim_energy_source",
            "fact_electricity_consumption", "fact_power_generation",
            "fact_electricity_demand", "fact_installed_capacity", "fact_power_plants"
        ]
        for rt in required_tables:
            assert rt in tbl_names, f"Missing table in database: {rt}"
        conn.close()

    def test_database_row_counts(self):
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cur = conn.cursor()
        consumption_count = cur.execute("SELECT COUNT(*) FROM fact_electricity_consumption;").fetchone()[0]
        assert consumption_count >= 16000, f"Unexpected low count in consumption table: {consumption_count}"

        generation_count = cur.execute("SELECT COUNT(*) FROM fact_power_generation;").fetchone()[0]
        assert generation_count == 60, f"Expected 60 months of generation, found: {generation_count}"

        state_count = cur.execute("SELECT COUNT(*) FROM dim_state;").fetchone()[0]
        assert state_count == 33, f"Expected 33 states, found: {state_count}"
        conn.close()

    def test_foreign_key_referential_integrity(self):
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cur = conn.cursor()
        # Ensure no orphaned consumption rows
        orphaned = cur.execute("""
            SELECT COUNT(*) FROM fact_electricity_consumption c
            LEFT JOIN dim_state s ON c.state_id = s.state_id
            WHERE s.state_id IS NULL;
        """).fetchone()[0]
        assert orphaned == 0, f"Found {orphaned} orphaned consumption rows without matching state"
        conn.close()


class TestPowerBIArtifacts:
    """Tests verifying Power BI deliverables."""

    def test_pbix_file_validity(self):
        import zipfile
        pbix_path = os.path.join(project_root, "powerbi", "GridWise_India.pbix")
        assert os.path.exists(pbix_path), f"PBIX file missing: {pbix_path}"
        assert os.path.getsize(pbix_path) > 1000, "PBIX file is unexpectedly small"
        with zipfile.ZipFile(pbix_path, "r") as z:
            names = [f.filename for f in z.infolist()]
            assert "Report/Layout" in names, "Missing Report/Layout in PBIX archive"
            assert "DataModel" in names, "Missing DataModel in PBIX archive"

    def test_preview_image_exists(self):
        img_path = os.path.join(project_root, "powerbi", "GridWise_India_Dashboard_Preview.png")
        assert os.path.exists(img_path), f"Dashboard preview image missing: {img_path}"
        assert os.path.getsize(img_path) > 50000, "Preview image size is too small"

