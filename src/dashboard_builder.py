import os
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 1. Monthly generation
df_gen = pd.read_csv(os.path.join(project_root, "data", "raw", "cea_monthly_generation_by_source.csv"))

# 2. State supply position
df_supply = pd.read_csv(os.path.join(project_root, "data", "raw", "cea_state_power_supply_position.csv"))

# 3. Installed capacity
df_cap = pd.read_csv(os.path.join(project_root, "data", "raw", "cea_installed_capacity_by_source_sector.csv"))

# 4. State daily consumption
df_cons = pd.read_csv(os.path.join(project_root, "data", "processed", "cleaned_state_daily_consumption.csv"))

print("Data loaded successfully.")

# Prepare Monthly Generation by Fiscal Year
monthly_gen_records = []
for _, row in df_gen.iterrows():
    monthly_gen_records.append({
        "date": row["date"],
        "fiscal_year": row["fiscal_year"],
        "year": int(row["year"]),
        "month": int(row["month"]),
        "month_name": row["month_name"],
        "total_gen_mu": round(float(row["gen_total_generation_mu"]), 2),
        "thermal_mu": round(float(row["gen_total_thermal_mu"]), 2),
        "thermal_coal_mu": round(float(row["gen_thermal_coal_mu"]), 2),
        "thermal_gas_mu": round(float(row["gen_thermal_gas_mu"]), 2),
        "thermal_lignite_diesel_mu": round(float(row["gen_thermal_lignite_diesel_mu"]), 2),
        "nuclear_mu": round(float(row["gen_total_nuclear_mu"]), 2),
        "hydro_mu": round(float(row["gen_total_hydro_mu"]), 2),
        "res_mu": round(float(row["gen_total_res_mu"]), 2),
        "solar_mu": round(float(row["gen_solar_mu"]), 2),
        "wind_mu": round(float(row["gen_wind_mu"]), 2),
        "other_res_mu": round(float(row["gen_other_res_mu"]), 2),
        "clean_gen_mu": round(float(row["gen_total_renewable_including_large_hydro_mu"]), 2),
        "res_share_pct": round(float(row["renewable_share_pct"]), 2),
        "clean_share_pct": round(float(row["clean_energy_share_pct"]), 2)
    })

# Prepare Installed Capacity by Fiscal Year & Fuel Source
cap_grouped = df_cap.groupby(["fiscal_year", "fuel_source"])["capacity_mw"].sum().reset_index()
installed_cap_records = []
for _, row in cap_grouped.iterrows():
    installed_cap_records.append({
        "fiscal_year": row["fiscal_year"],
        "fuel_source": row["fuel_source"],
        "capacity_mw": round(float(row["capacity_mw"]), 2),
        "capacity_gw": round(float(row["capacity_mw"]) / 1000.0, 3)
    })

# Total capacity by FY summary
cap_summary = df_cap.groupby("fiscal_year")["capacity_mw"].sum().reset_index()
cap_summary_records = {row["fiscal_year"]: round(float(row["capacity_mw"]) / 1000.0, 2) for _, row in cap_summary.iterrows()}

# State Supply Position by State and Fiscal Year
supply_records = []
for _, row in df_supply.iterrows():
    supply_records.append({
        "state": row["state"],
        "region": row["region"],
        "fiscal_year": row["fiscal_year"],
        "energy_requirement_mu": round(float(row["energy_requirement_mu"]), 2),
        "energy_supplied_mu": round(float(row["energy_supplied_mu"]), 2),
        "energy_deficit_mu": round(float(row["energy_deficit_mu"]), 2),
        "energy_deficit_pct": round(float(row["energy_deficit_pct"]), 2),
        "peak_demand_mw": round(float(row["peak_demand_mw"]), 2),
        "peak_met_mw": round(float(row["peak_met_mw"]), 2),
        "peak_deficit_pct": round(float(row["peak_deficit_pct"]), 2)
    })

# State Daily Consumption Summary (Averaged and Total per state)
state_cons_summary = df_cons.groupby("state").agg(
    total_mu=("consumption_mu", "sum"),
    mean_daily_mu=("consumption_mu", "mean"),
    region=("region", "first")
).reset_index().sort_values(by="mean_daily_mu", ascending=False)

state_cons_records = []
for _, row in state_cons_summary.iterrows():
    state_cons_records.append({
        "state": row["state"],
        "region": row["region"],
        "total_mu": round(float(row["total_mu"]), 2),
        "mean_daily_mu": round(float(row["mean_daily_mu"]), 2)
    })

# 5. Run Exact Forecast Pipeline to get Out-of-Sample Points
ts = df_cons.groupby("date")["consumption_mu"].sum().reset_index()
ts["date"] = pd.to_datetime(ts["date"])
ts = ts.sort_values("date").reset_index(drop=True)

ts["day_of_week"] = ts["date"].dt.dayofweek
ts["day_of_month"] = ts["date"].dt.day
ts["month"] = ts["date"].dt.month
ts["day_of_year"] = ts["date"].dt.dayofyear
ts["is_weekend"] = ts["day_of_week"].isin([5, 6]).astype(int)
ts["lag_1"] = ts["consumption_mu"].shift(1)
ts["lag_7"] = ts["consumption_mu"].shift(7)
ts["lag_14"] = ts["consumption_mu"].shift(14)
ts["rolling_mean_7"] = ts["consumption_mu"].shift(1).rolling(7).mean()
ts["rolling_std_7"] = ts["consumption_mu"].shift(1).rolling(7).std()

df_model = ts.dropna().reset_index(drop=True)
split_idx = int(len(df_model) * 0.80)
train = df_model.iloc[:split_idx].copy()
test = df_model.iloc[split_idx:].copy()

feature_cols = [
    "day_of_week", "day_of_month", "month", "day_of_year", "is_weekend",
    "lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_std_7"
]

X_train, y_train = train[feature_cols], train["consumption_mu"]
X_test, y_test = test[feature_cols], test["consumption_mu"]

ridge = Ridge(alpha=10.0)
ridge.fit(X_train, y_train)
y_pred_ridge = ridge.predict(X_test)

rf = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

# Calculate residuals and 95% confidence interval for RF
residuals = y_test.values - y_pred_rf
residual_std = float(np.std(residuals))

forecast_records = []
for i in range(len(test)):
    dt_str = test["date"].iloc[i].strftime("%Y-%m-%d")
    actual = float(y_test.iloc[i])
    rf_val = float(y_pred_rf[i])
    ridge_val = float(y_pred_ridge[i])
    naive_val = float(test["lag_1"].iloc[i])
    forecast_records.append({
        "date": dt_str,
        "actual": round(actual, 2),
        "rf_forecast": round(rf_val, 2),
        "ridge_forecast": round(ridge_val, 2),
        "naive_baseline": round(naive_val, 2),
        "ci_lower": round(max(0, rf_val - 1.96 * residual_std), 2),
        "ci_upper": round(rf_val + 1.96 * residual_std, 2)
    })

print(f"Generated {len(forecast_records)} forecast points. Residual Std: {residual_std:.2f}")

# Master data package
dashboard_data = {
    "metadata": {
        "title": "GridWise India – Energy Performance Dashboard",
        "description": "Comprehensive Electricity Consumption, Demand Forecasting & Energy Performance Analytics",
        "sources": [
            "Central Electricity Authority (CEA) Monthly Generation Reports",
            "NITI Aayog India Climate & Energy Dashboard (ICED)",
            "POSOCO / GRID-INDIA National Load Dispatch Centre",
            "World Resources Institute (WRI) Global Power Plant Database"
        ],
        "fiscal_years": sorted(df_gen["fiscal_year"].unique().tolist()),
        "states": sorted(df_supply["state"].unique().tolist()),
        "fuel_sources": ["Thermal", "Hydro", "Nuclear", "Renewable Energy (RES)"],
        "metrics_summary": {
            "fy24_generation_mu": 1739091.00,
            "fy24_generation_bu": 1739.09,
            "fy24_res_share_pct": 13.17,
            "fy24_hydro_share_pct": 7.71,
            "fy24_clean_share_pct": 20.88,
            "fy24_installed_capacity_gw": 441.97,
            "total_states": 33,
            "rf_mape": 3.40,
            "ridge_mape": 3.47,
            "naive_mape": 3.23
        }
    },
    "monthly_generation": monthly_gen_records,
    "installed_capacity": installed_cap_records,
    "capacity_summary": cap_summary_records,
    "state_supply": supply_records,
    "state_consumption": state_cons_records,
    "demand_forecast": forecast_records
}

# Create dashboard directories
os.makedirs(os.path.join(project_root, "dashboard", "css"), exist_ok=True)
os.makedirs(os.path.join(project_root, "dashboard", "js"), exist_ok=True)
os.makedirs(os.path.join(project_root, "dashboard", "data"), exist_ok=True)

# Write JSON
json_path = os.path.join(project_root, "dashboard", "data", "gridwise_data.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(dashboard_data, f, indent=2)

# Also write JS version for direct browser loading (zero CORS / file:// friction)
js_path = os.path.join(project_root, "dashboard", "data", "gridwise_data.js")
with open(js_path, "w", encoding="utf-8") as f:
    f.write("window.GRIDWISE_DATA = " + json.dumps(dashboard_data, indent=2) + ";\n")

print(f"Data files written successfully:\n  {json_path}\n  {js_path}")
