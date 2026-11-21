"""
GridWise India - Data Visualization Engine
==========================================
Generates publication-quality charts and visual analytics saved in
reports/figures/. Uses clean light-theme typography, exact units,
and professional styling suitable for analytics portfolios.
"""

import os
import sys
import matplotlib
matplotlib.use("Agg")  # Non-interactive headless backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Ensure project root in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data_loader import (
    load_daily_consumption,
    load_monthly_state_consumption,
    load_monthly_generation,
    load_state_power_supply_position,
    load_installed_capacity,
    load_power_plants
)
from src.utilities import logger

FIGURES_DIR = os.path.join(project_root, "reports", "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

# Styling defaults
plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["grid.color"] = "#EAEAEA"
plt.rcParams["grid.linestyle"] = "--"


def plot_top10_state_consumption(df_daily: pd.DataFrame):
    """Bar chart: Top 10 States by Total Electricity Consumption."""
    state_totals = df_daily.groupby(["state", "region"])["consumption_mu"].sum().reset_index()
    top10 = state_totals.sort_values(by="consumption_mu", ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    colors = sns.color_palette("crest", len(top10))
    bars = ax.barh(top10["state"], top10["consumption_mu"] / 1000.0, color=colors, edgecolor="#333333", linewidth=0.5)

    ax.invert_yaxis()
    ax.set_title("Top 10 Indian States by Electricity Consumption (Jan 2019 - Dec 2020)", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Total Electricity Consumption (Thousand Million Units / BU)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("State", fontsize=11, fontweight="medium", color="#2D3748")

    # Add data labels
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 2.0, bar.get_y() + bar.get_height() / 2, f"{w:,.1f} BU", ha="left", va="center", fontsize=9, color="#2D3748", fontweight="semibold")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "01_top10_states_consumption.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_daily_consumption_trend(df_daily: pd.DataFrame):
    """Line chart: National Daily Electricity Consumption with 30-Day Moving Average."""
    daily_nat = df_daily.groupby("date")["consumption_mu"].sum().reset_index()
    daily_nat["ma30"] = daily_nat["consumption_mu"].rolling(30, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=300)
    ax.plot(daily_nat["date"], daily_nat["consumption_mu"], color="#CBD5E1", linewidth=0.9, label="Daily Actual (MU)")
    ax.plot(daily_nat["date"], daily_nat["ma30"], color="#0284C7", linewidth=2.2, label="30-Day Moving Average (MU)")

    # Highlight COVID lockdown drop (March-April 2020)
    lockdown_date = pd.to_datetime("2020-03-25")
    ax.axvline(lockdown_date, color="#DC2626", linestyle=":", linewidth=1.5, alpha=0.85)
    ax.annotate("National COVID-19 Lockdown\n(Steep Industrial Demand Drop)",
                xy=(lockdown_date, 3600), xytext=(pd.to_datetime("2019-10-15"), 2700),
                arrowprops=dict(facecolor="#DC2626", arrowstyle="->", lw=1.2),
                fontsize=9.5, fontweight="bold", color="#DC2626",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FEF2F2", ec="#DC2626", lw=0.8))

    ax.set_title("All-India Daily Electricity Consumption Trend (2019 - 2020)", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Observation Date", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("Electricity Consumption (Million Units / MU)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.legend(frameon=True, loc="upper right")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "02_daily_national_consumption_trend.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_regional_consumption_boxplot(df_daily: pd.DataFrame):
    """Box plot: Regional Daily Electricity Consumption Distribution."""
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=300)
    palette = {"WR": "#3B82F6", "SR": "#10B981", "NR": "#F59E0B", "ER": "#8B5CF6", "NER": "#EC4899"}
    region_labels = {
        "WR": "Western\n(WR)", "SR": "Southern\n(SR)",
        "NR": "Northern\n(NR)", "ER": "Eastern\n(ER)",
        "NER": "North-Eastern\n(NER)"
    }

    df_copy = df_daily.copy()
    df_copy["region_label"] = df_copy["region"].map(region_labels)

    sns.boxplot(
        data=df_copy, x="region_label", y="consumption_mu",
        palette=list(palette.values()), ax=ax, width=0.55,
        flierprops=dict(marker="o", markersize=3, alpha=0.4)
    )

    ax.set_title("Regional Distribution of Daily State Electricity Consumption", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Electrical Region", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("State Daily Consumption (MU / GWh)", fontsize=11, fontweight="medium", color="#2D3748")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "03_regional_consumption_distribution.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_monthly_generation_mix_stacked(df_gen: pd.DataFrame):
    """Stacked Area / Bar chart: All-India Annual Power Generation by Fuel Source."""
    annual_gen = df_gen.groupby("fiscal_year").agg(
        Coal=("gen_thermal_coal_mu", lambda x: x.sum() / 1000.0),
        Gas_Lignite=("gen_thermal_gas_mu", lambda x: (x.sum() + df_gen.loc[x.index, "gen_thermal_lignite_diesel_mu"].sum()) / 1000.0),
        Nuclear=("gen_nuclear_mu", lambda x: x.sum() / 1000.0),
        Hydro=("gen_hydro_mu", lambda x: x.sum() / 1000.0),
        Solar=("gen_solar_mu", lambda x: x.sum() / 1000.0),
        Wind=("gen_wind_mu", lambda x: x.sum() / 1000.0),
        Other_RES=("gen_other_res_mu", lambda x: x.sum() / 1000.0)
    ).reset_index()

    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    x = annual_gen["fiscal_year"]

    colors = ["#475569", "#94A3B8", "#8B5CF6", "#0284C7", "#F59E0B", "#10B981", "#14B8A6"]
    bottom = np.zeros(len(annual_gen))

    fuel_names = ["Coal", "Gas & Lignite", "Nuclear", "Hydro", "Solar", "Wind", "Other RES"]
    cols = ["Coal", "Gas_Lignite", "Nuclear", "Hydro", "Solar", "Wind", "Other_RES"]

    for col, name, color in zip(cols, fuel_names, colors):
        values = annual_gen[col].values
        ax.bar(x, values, bottom=bottom, label=name, color=color, width=0.55, edgecolor="#FFFFFF", linewidth=0.8)
        bottom += values

    # Add total labels on top
    for idx, total in enumerate(bottom):
        ax.text(idx, total + 20, f"{total:,.1f} BU", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1E293B")

    ax.set_title("All-India Annual Electricity Generation Mix (FY 2019-20 to FY 2023-24)", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Fiscal Year", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("Gross Electricity Generation (Billion Units / BU)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylim(0, bottom.max() * 1.12)
    ax.legend(frameon=True, loc="upper left", bbox_to_anchor=(1.01, 1.0))

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "04_annual_generation_mix_stacked.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_seasonal_generation_profiles(df_gen: pd.DataFrame):
    """Line chart: Monthly Seasonal Profiles for Solar, Wind, Hydro, and Coal."""
    df_gen["month_num"] = df_gen["date"].dt.month
    monthly_profile = df_gen.groupby("month_num").agg(
        Solar=("gen_solar_mu", "mean"),
        Wind=("gen_wind_mu", "mean"),
        Hydro=("gen_hydro_mu", "mean"),
        Coal=("gen_thermal_coal_mu", lambda x: x.mean() / 5.0)  # Scaled for visual comparison
    ).reset_index()

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_profile["month_name"] = [month_names[m-1] for m in monthly_profile["month_num"]]

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.plot(monthly_profile["month_name"], monthly_profile["Solar"], marker="o", color="#F59E0B", linewidth=2.2, label="Solar PV (MU)")
    ax.plot(monthly_profile["month_name"], monthly_profile["Wind"], marker="s", color="#10B981", linewidth=2.2, label="Wind Energy (MU)")
    ax.plot(monthly_profile["month_name"], monthly_profile["Hydro"], marker="^", color="#0284C7", linewidth=2.2, label="Large Hydro (MU)")
    ax.plot(monthly_profile["month_name"], monthly_profile["Coal"], marker="d", color="#475569", linewidth=1.8, linestyle="--", label="Coal Generation / 5 (MU)")

    ax.set_title("Seasonal Complementarity of Indian Power Generation Sources", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Month of the Year", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("Monthly Average Generation (MU)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.legend(frameon=True, loc="upper right")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "05_seasonal_generation_profiles.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_installed_capacity_trajectory(df_cap: pd.DataFrame):
    """Area / Line chart: Installed Generation Capacity Growth (Conventional vs Renewable)."""
    cap_agg = df_cap.groupby(["fiscal_year", "energy_type"])["capacity_mw"].sum().unstack().reset_index()
    cap_agg["Conventional_GW"] = cap_agg["Conventional"] / 1000.0
    cap_agg["Renewable_GW"] = cap_agg["Renewable"] / 1000.0
    cap_agg["Total_GW"] = cap_agg["Conventional_GW"] + cap_agg["Renewable_GW"]

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    x = cap_agg["fiscal_year"]
    ax.bar(x, cap_agg["Conventional_GW"], label="Conventional (Coal, Gas, Nuclear)", color="#64748B", width=0.5)
    ax.bar(x, cap_agg["Renewable_GW"], bottom=cap_agg["Conventional_GW"], label="Renewables (Solar, Wind, Hydro, Bio)", color="#10B981", width=0.5)

    for idx, (tot, ren) in enumerate(zip(cap_agg["Total_GW"], cap_agg["Renewable_GW"])):
        ren_pct = (ren / tot) * 100
        ax.text(idx, tot + 5, f"{tot:.1f} GW\n({ren_pct:.1f}% RES)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1E293B")

    ax.set_title("Evolution of India's Installed Generation Capacity (March 2019 - March 2024)", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xlabel("Fiscal Year End", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("Total Installed Capacity (Gigawatts / GW)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylim(0, cap_agg["Total_GW"].max() * 1.15)
    ax.legend(frameon=True, loc="upper left")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "06_installed_capacity_growth.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_supply_demand_gap(df_supply: pd.DataFrame):
    """Bar chart: National Energy Requirement vs Availability and Deficit Trend."""
    nat_supply = df_supply.groupby("fiscal_year").agg(
        Requirement=("energy_requirement_mu", lambda x: x.sum() / 1000.0),
        Availability=("energy_supplied_mu", lambda x: x.sum() / 1000.0),
        Deficit=("energy_deficit_mu", lambda x: x.sum() / 1000.0)
    ).reset_index()

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    x = np.arange(len(nat_supply))
    width = 0.35

    ax.bar(x - width/2, nat_supply["Requirement"], width, label="Energy Requirement (BU)", color="#0284C7", edgecolor="#FFFFFF")
    ax.bar(x + width/2, nat_supply["Availability"], width, label="Energy Supplied (BU)", color="#10B981", edgecolor="#FFFFFF")

    ax.set_title("All-India Energy Requirement vs Availability (FY 2018-19 to FY 2023-24)", fontsize=13, fontweight="bold", pad=12, color="#1A202C")
    ax.set_xticks(x)
    ax.set_xticklabels(nat_supply["fiscal_year"])
    ax.set_xlabel("Fiscal Year", fontsize=11, fontweight="medium", color="#2D3748")
    ax.set_ylabel("Energy (Billion Units / BU)", fontsize=11, fontweight="medium", color="#2D3748")
    ax.legend(frameon=True, loc="upper left")

    # Annotate deficit
    for i, def_val in enumerate(nat_supply["Deficit"]):
        def_pct = (def_val / nat_supply["Requirement"].iloc[i]) * 100
        ax.text(i, nat_supply["Availability"].iloc[i] * 0.92, f"Deficit: {def_pct:.2f}%", ha="center", va="top", fontsize=8.5, fontweight="bold", color="#FFFFFF", bbox=dict(boxstyle="square,pad=0.2", fc="#DC2626", ec="none"))

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "07_supply_demand_balance.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def plot_correlation_matrix(df_gen: pd.DataFrame):
    """Heatmap: Correlation Matrix of Fuel Source Generation."""
    cols = [
        "gen_thermal_coal_mu", "gen_thermal_gas_mu", "gen_nuclear_mu",
        "gen_hydro_mu", "gen_solar_mu", "gen_wind_mu", "gen_total_generation_mu"
    ]
    corr = df_gen[cols].corr()
    clean_labels = ["Coal", "Gas", "Nuclear", "Hydro", "Solar", "Wind", "Total Gen"]

    fig, ax = plt.subplots(figsize=(8, 6.5), dpi=300)
    sns.heatmap(
        corr, annot=True, fmt=".2f", cmap="vlag", center=0,
        xticklabels=clean_labels, yticklabels=clean_labels,
        cbar_kws={"label": "Pearson Correlation Coefficient"},
        ax=ax, square=True, linewidths=0.5
    )

    ax.set_title("Correlation Heatmap: Fuel Generation Interactions", fontsize=12, fontweight="bold", pad=12, color="#1A202C")
    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "08_fuel_generation_correlation_heatmap.png")
    plt.savefig(out_path)
    plt.close()
    logger.info(f"Saved: {out_path}")


def generate_all_visualizations():
    """Generates and saves the full suite of portfolio charts."""
    logger.info("Generating publication-grade visualization suite...")
    df_daily = load_daily_consumption()
    df_gen = load_monthly_generation()
    df_supply = load_state_power_supply_position()
    df_cap = load_installed_capacity()

    plot_top10_state_consumption(df_daily)
    plot_daily_consumption_trend(df_daily)
    plot_regional_consumption_boxplot(df_daily)
    plot_monthly_generation_mix_stacked(df_gen)
    plot_seasonal_generation_profiles(df_gen)
    plot_installed_capacity_trajectory(df_cap)
    plot_supply_demand_gap(df_supply)
    plot_correlation_matrix(df_gen)
    logger.info("All visualizations generated successfully in reports/figures/.")


if __name__ == "__main__":
    generate_all_visualizations()
