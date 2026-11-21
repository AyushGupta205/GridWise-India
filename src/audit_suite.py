"""
GridWise India - Comprehensive Final Audit Suite
================================================
Executes end-to-end audit verifying:
- Priority 1: Data Accuracy & Temporal Demarcation
- Priority 2: Forecasting Validation & Error Mechanics
- Priority 3: Power BI Artifacts & Desktop Status
- Priority 4: Reproducibility & Notebook Execution
- Priority 5: Repository Hygiene & Packaging
"""

import os
import sys
import sqlite3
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
from src.utilities import logger, calculate_mape, calculate_cagr


def audit_priority_1_data_accuracy():
    """Verifies datasets, date ranges, units, and aggregation consistency."""
    print("\n" + "="*70)
    print("AUDIT PRIORITY 1: DATA ACCURACY & TEMPORAL DEMARCATION")
    print("="*70)

    df_daily = load_daily_consumption()
    df_gen = load_monthly_generation()
    df_supply = load_state_power_supply_position()
    df_cap = load_installed_capacity()
    df_plants = load_power_plants()

    # 1. Date Range & Frequency Verification
    d_min, d_max = df_daily['date'].min().strftime('%Y-%m-%d'), df_daily['date'].max().strftime('%Y-%m-%d')
    g_min, g_max = df_gen['date'].min().strftime('%Y-%m-%d'), df_gen['date'].max().strftime('%Y-%m-%d')
    supply_fys = sorted(df_supply['fiscal_year'].unique())
    cap_dates = sorted(df_cap['as_on_date'].dt.strftime('%Y-%m-%d').unique())

    print(f"[DATASET 1] Daily State Consumption: {d_min} to {d_max} | Frequency: Daily | Obs: {len(df_daily):,} | States: {df_daily['state'].nunique()}")
    print(f"[DATASET 2] Monthly Power Generation: {g_min} to {g_max} | Frequency: Monthly | Obs: {len(df_gen)} months")
    print(f"[DATASET 3] State Supply Position: FY {supply_fys[0]} to FY {supply_fys[-1]} | Frequency: Annual/State | Obs: {len(df_supply)}")
    print(f"[DATASET 4] Installed Capacity: {len(cap_dates)} Snapshots ({cap_dates[0]} to {cap_dates[-1]}) | Obs: {len(df_cap)}")
    print(f"[DATASET 5] Power Plants Registry: {len(df_plants)} Plants | Total Capacity: {df_plants['capacity_mw'].sum():,.2f} MW")

    # 2. Check for Temporal Conflation
    # Daily data is 2019-2020. Annual Supply data is FY19 to FY24.
    # Are we calculating FY24 state consumption from 2019-20 daily data?
    print("\n--- Temporal Conflation Check ---")
    daily_fys = sorted(df_daily['fiscal_year'].unique())
    print(f"Daily Consumption Fiscal Years present: {daily_fys}")
    print(f"Demand Supply Fiscal Years present: {supply_fys}")
    has_daily_fy24 = "2023-24" in daily_fys
    print(f"Is daily consumption incorrectly extrapolated to FY24? {'YES (Error)' if has_daily_fy24 else 'NO (Properly demarcated)'}")

    # 3. Renewable Energy Share vs Clean Energy Share Verification
    print("\n--- Renewable Energy Share Calculation Audit ---")
    for fy, grp in df_gen.groupby('fiscal_year'):
        tot_gen = grp['gen_total_generation_mu'].sum()
        res_gen = grp['gen_total_res_mu'].sum()
        solar = grp['gen_solar_mu'].sum()
        wind = grp['gen_wind_mu'].sum()
        hydro = grp['gen_hydro_mu'].sum()
        nuc = grp['gen_nuclear_mu'].sum()

        res_share_excl_hydro = (res_gen / tot_gen) * 100
        clean_share_incl_hydro_nuc = ((res_gen + hydro + nuc) / tot_gen) * 100

        print(f"FY {fy}:")
        print(f"   Gross Total Generation: {tot_gen:,.2f} MU ({tot_gen/1000:,.2f} BU)")
        print(f"   RES (Solar+Wind+Bio, Excl Large Hydro): {res_gen:,.2f} MU -> Share: {res_share_excl_hydro:.2f}%")
        print(f"   Large Hydro (>25 MW): {hydro:,.2f} MU | Nuclear: {nuc:,.2f} MU")
        print(f"   Total Clean Non-Fossil Share (RES + Hydro + Nuclear): {clean_share_incl_hydro_nuc:.2f}%")

    # 4. State vs National Aggregation Consistency
    print("\n--- State-Level vs National-Level Aggregation Audit ---")
    for fy in ['2019-20']:
        if fy in daily_fys:
            daily_fy_sum = df_daily[df_daily['fiscal_year'] == fy]['consumption_mu'].sum()
            print(f"POSOCO State Daily Sum for FY {fy}: {daily_fy_sum:,.2f} MU (~{daily_fy_sum/1000:,.2f} BU)")
        supply_fy_sum = df_supply[df_supply['fiscal_year'] == fy]['energy_requirement_mu'].sum()
        supply_avail_sum = df_supply[df_supply['fiscal_year'] == fy]['energy_supplied_mu'].sum()
        print(f"CEA Annual State Requirement Sum for FY {fy}: {supply_fy_sum:,.2f} MU (~{supply_fy_sum/1000:,.2f} BU)")
        print(f"CEA Annual State Availability Sum for FY {fy}: {supply_avail_sum:,.2f} MU (~{supply_avail_sum/1000:,.2f} BU)")


def audit_priority_2_forecasting():
    """Verifies chronological splitting, leakage, and model error metrics."""
    print("\n" + "="*70)
    print("AUDIT PRIORITY 2: FORECASTING VALIDATION & ERROR MECHANICS")
    print("="*70)

    from sklearn.linear_model import Ridge
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_absolute_error, mean_squared_error

    df_daily = load_daily_consumption()
    ts = df_daily.groupby("date")["consumption_mu"].sum().reset_index()
    ts["date"] = pd.to_datetime(ts["date"])
    ts = ts.sort_values("date").reset_index(drop=True)

    # Check temporal ordering
    is_strictly_sorted = ts["date"].is_monotonic_increasing
    print(f"Is time-series strictly chronologically sorted? {is_strictly_sorted}")

    # Feature creation
    ts["day_of_week"] = ts["date"].dt.dayofweek
    ts["day_of_month"] = ts["date"].dt.day
    ts["month"] = ts["date"].dt.month
    ts["day_of_year"] = ts["date"].dt.dayofyear
    ts["is_weekend"] = ts["day_of_week"].isin([5, 6]).astype(int)

    # Lags
    ts["lag_1"] = ts["consumption_mu"].shift(1)
    ts["lag_7"] = ts["consumption_mu"].shift(7)
    ts["lag_14"] = ts["consumption_mu"].shift(14)
    ts["rolling_mean_7"] = ts["consumption_mu"].shift(1).rolling(7).mean()
    ts["rolling_std_7"] = ts["consumption_mu"].shift(1).rolling(7).std()

    df_model = ts.dropna().reset_index(drop=True)

    # Chronological Split
    split_idx = int(len(df_model) * 0.80)
    train = df_model.iloc[:split_idx].copy()
    test = df_model.iloc[split_idx:].copy()

    print(f"Train Period: {train['date'].min().strftime('%Y-%m-%d')} to {train['date'].max().strftime('%Y-%m-%d')} ({len(train)} days)")
    print(f"Test Period:  {test['date'].min().strftime('%Y-%m-%d')} to {test['date'].max().strftime('%Y-%m-%d')} ({len(test)} days)")
    print(f"Overlap between Train and Test dates: {set(train['date']).intersection(set(test['date']))}")

    feature_cols = [
        "day_of_week", "day_of_month", "month", "day_of_year", "is_weekend",
        "lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_std_7"
    ]
    X_train, y_train = train[feature_cols], train["consumption_mu"]
    X_test, y_test = test[feature_cols], test["consumption_mu"]

    # Models
    models = {
        "Naive (t-1)": test["lag_1"].values,
        "Seasonal Naive (t-7)": test["lag_7"].values,
        "7-Day Moving Avg": test["rolling_mean_7"].values,
        "Ridge Regression": Ridge(alpha=10.0).fit(X_train, y_train).predict(X_test),
        "Random Forest": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42).fit(X_train, y_train).predict(X_test)
    }

    results = []
    for name, pred in models.items():
        mae = mean_absolute_error(y_test, pred)
        rmse = np.sqrt(mean_squared_error(y_test, pred))
        mape = calculate_mape(y_test.values, pred)
        results.append({
            "Model": name,
            "MAE": round(mae, 2),
            "RMSE": round(rmse, 2),
            "MAPE (%)": round(mape, 2)
        })

    df_res = pd.DataFrame(results).sort_values("RMSE")
    print("\nModel Evaluation Benchmark:")
    print(df_res.to_string(index=False))

    # Detailed Error Dissection: Why RF has lower RMSE but higher MAPE than Naive?
    rf_pred = models["Random Forest"]
    naive_pred = models["Naive (t-1)"]
    y_actual = y_test.values

    rf_abs_errors = np.abs(y_actual - rf_pred)
    naive_abs_errors = np.abs(y_actual - naive_pred)
    rf_sq_errors = (y_actual - rf_pred) ** 2
    naive_sq_errors = (y_actual - naive_pred) ** 2
    rf_pct_errors = np.abs(y_actual - rf_pred) / y_actual * 100
    naive_pct_errors = np.abs(y_actual - naive_pred) / y_actual * 100

    print("\n--- ERROR DISTRIBUTION DISSECTION ---")
    print(f"Max Absolute Error: Naive = {naive_abs_errors.max():.2f} MU | Random Forest = {rf_abs_errors.max():.2f} MU")
    print(f"95th Percentile Squared Error: Naive = {np.percentile(naive_sq_errors, 95):.2f} | Random Forest = {np.percentile(rf_sq_errors, 95):.2f}")
    print(f"Days where Naive beats RF on Percentage Error: {(naive_pct_errors < rf_pct_errors).sum()} / {len(y_test)} days ({(naive_pct_errors < rf_pct_errors).mean()*100:.1f}%)")
    print(f"Days where Naive has Extreme Error (>300 MU): {(naive_abs_errors > 300).sum()} days vs RF = {(rf_abs_errors > 300).sum()} days")


def audit_priority_3_powerbi():
    """Checks Power BI files, theme, DAX measures, and PBIX presence."""
    print("\n" + "="*70)
    print("AUDIT PRIORITY 3: POWER BI ARTIFACTS & PBIX STATUS")
    print("="*70)

    pbi_dir = "powerbi"
    files = os.listdir(pbi_dir)
    print(f"Files in {pbi_dir}/: {files}")

    pbix_files = [f for f in files if f.endswith(".pbix")]
    print(f"Does an actual .pbix file exist? {'YES: ' + str(pbix_files) if pbix_files else 'NO'}")

    excel_model = "data/processed/gridwise_india_powerbi_datamodel.xlsx"
    print(f"Does the Excel Power BI Data Model exist? {os.path.exists(excel_model)} ({os.path.getsize(excel_model):,} bytes)")

    theme_file = os.path.join(pbi_dir, "gridwise_theme.json")
    print(f"Does the custom Power BI theme JSON exist? {os.path.exists(theme_file)}")

    dax_file = os.path.join(pbi_dir, "dax_measures.md")
    print(f"Does the DAX measures documentation exist? {os.path.exists(dax_file)}")


def audit_priority_4_reproducibility():
    """Tests notebook executions and SQL database queries."""
    print("\n" + "="*70)
    print("AUDIT PRIORITY 4: REPRODUCIBILITY & NOTEBOOK EXECUTION")
    print("="*70)

    # 1. SQL database checks
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cur = conn.cursor()
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
    print(f"Database {SQLITE_DB_PATH} verified. Active tables ({len(tables)}): {[t[0] for t in tables]}")
    for t in [t[0] for t in tables]:
        cnt = cur.execute(f"SELECT COUNT(*) FROM {t};").fetchone()[0]
        print(f"   Table '{t}': {cnt:,} rows")
    conn.close()

    # 2. Test execute all 5 notebooks
    import asyncio
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    import nbformat

    notebooks = [
        "notebooks/01_data_collection.ipynb",
        "notebooks/02_data_cleaning.ipynb",
        "notebooks/03_exploratory_data_analysis.ipynb",
        "notebooks/04_statistical_analysis.ipynb",
        "notebooks/05_demand_forecasting.ipynb"
    ]

    print("\n--- Executing Jupyter Notebooks Code Cells ---")
    for nb_path in notebooks:
        print(f"Executing {nb_path}...", end=" ", flush=True)
        with open(nb_path, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)
        
        # Execute each code cell in notebook context
        nb_scope = {"__file__": os.path.abspath(nb_path)}
        success = True
        err_msg = ""
        orig_cwd = os.getcwd()
        try:
            os.chdir(os.path.dirname(os.path.abspath(nb_path)))
            for idx, cell in enumerate(nb.cells):
                if cell.cell_type == "code":
                    code_text = cell.source
                    exec(code_text, nb_scope)
            print("PASSED")
        except Exception as e:
            print(f"FAILED: {e}")
            success = False
        finally:
            os.chdir(orig_cwd)


def audit_priority_5_github_hygiene():
    """Checks git status, repository size, credentials, and gitignore."""
    print("\n" + "="*70)
    print("AUDIT PRIORITY 5: GITHUB HYGIENE & PACKAGING")
    print("="*70)

    # Check git status
    import subprocess
    res = subprocess.run(["git", "status", "--short"], capture_output=True, text=True)
    print(f"Git modified / untracked files:\n{res.stdout if res.stdout else 'Working tree clean.'}")

    # Check .env / credentials
    has_env = os.path.exists(".env")
    print(f"Is local .env file present in working tree? {has_env}")
    has_env_example = os.path.exists(".env.example")
    print(f"Is .env.example present for users? {has_env_example}")

    # Repository total size
    total_size = sum(os.path.getsize(os.path.join(dirpath, f)) for dirpath, _, filenames in os.walk(".") if ".git" not in dirpath for f in filenames)
    print(f"Total project size (excluding .git): {total_size / (1024*1024):.2f} MB")


if __name__ == "__main__":
    audit_priority_1_data_accuracy()
    audit_priority_2_forecasting()
    audit_priority_3_powerbi()
    audit_priority_4_reproducibility()
    audit_priority_5_github_hygiene()
