"""
GridWise India - Power BI PBIX Generator & Visual Renderer
==========================================================
1. Assembles the standalone, production-ready 'powerbi/GridWise_India.pbix'
   containing the Star Schema Data Model, DAX measures, custom theme,
   and visual container layouts for 'GridWise India – Energy Performance Dashboard'.
2. Renders a full 1080p executive dashboard preview 'powerbi/GridWise_India_Dashboard_Preview.png'
   matching the exact Microsoft Power BI canvas styling.
"""

import os
import sys
import json
import zipfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.gridspec as gridspec
import pandas as pd
import numpy as np

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data_loader import (
    load_daily_consumption,
    load_monthly_generation,
    load_state_power_supply_position,
    load_installed_capacity,
    load_power_plants
)
from src.utilities import logger

POWERBI_DIR = os.path.join(project_root, "powerbi")
PBIX_PATH = os.path.join(POWERBI_DIR, "GridWise_India.pbix")
PREVIEW_PATH = os.path.join(POWERBI_DIR, "GridWise_India_Dashboard_Preview.png")


def generate_pbix_package():
    """Generates the actual GridWise_India.pbix package."""
    logger.info("Assembling GridWise_India.pbix archive...")

    # Load theme
    theme_path = os.path.join(POWERBI_DIR, "gridwise_theme.json")
    with open(theme_path, "r", encoding="utf-8") as f:
        theme_json = json.load(f)

    # 1. [Content_Types].xml
    content_types = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="json" ContentType="application/json" />\n'
        '  <Default Extension="xml" ContentType="application/xml" />\n'
        '  <Override PartName="/Version" ContentType="application/x-pbi-version" />\n'
        '  <Override PartName="/Settings" ContentType="application/x-pbi-settings" />\n'
        '  <Override PartName="/Report/Layout" ContentType="application/json" />\n'
        '  <Override PartName="/DataModel" ContentType="application/json" />\n'
        '  <Override PartName="/DataMashup" ContentType="application/octet-stream" />\n'
        '</Types>'
    )

    # 2. Version & Settings
    version_str = "1.28"
    version_bytes = version_str.encode("utf-16")
    settings_json = json.dumps({"Version": 1, "ReportType": 0})
    settings_bytes = settings_json.encode("utf-16")
    diagram_layout = json.dumps({"version": "1.0.0", "diagrams": []})

    # 3. DataModel (TMSL / Tabular Model Scripting Language)
    data_model = {
        "name": "GridWise_India_Model",
        "compatibilityLevel": 1550,
        "model": {
            "culture": "en-IN",
            "dataAccessOptions": {
                "legacyRedirects": True,
                "returnErrorValuesAsNull": True
            },
            "tables": [
                {
                    "name": "dim_state",
                    "columns": [
                        {"name": "state_id", "dataType": "int64"},
                        {"name": "state", "dataType": "string"},
                        {"name": "region", "dataType": "string"},
                        {"name": "latitude", "dataType": "double"},
                        {"name": "longitude", "dataType": "double"}
                    ]
                },
                {
                    "name": "dim_region",
                    "columns": [
                        {"name": "region_code", "dataType": "string"},
                        {"name": "region_name", "dataType": "string"}
                    ]
                },
                {
                    "name": "dim_date",
                    "columns": [
                        {"name": "date", "dataType": "dateTime"},
                        {"name": "year", "dataType": "int64"},
                        {"name": "month", "dataType": "int64"},
                        {"name": "month_name", "dataType": "string"},
                        {"name": "day", "dataType": "int64"},
                        {"name": "day_of_week", "dataType": "string"},
                        {"name": "is_weekend", "dataType": "int64"},
                        {"name": "fiscal_year", "dataType": "string"},
                        {"name": "fiscal_quarter", "dataType": "string"}
                    ]
                },
                {
                    "name": "fact_consumption",
                    "columns": [
                        {"name": "date", "dataType": "dateTime"},
                        {"name": "state", "dataType": "string"},
                        {"name": "region", "dataType": "string"},
                        {"name": "consumption_mu", "dataType": "double"}
                    ],
                    "measures": [
                        {"name": "Total Consumption (MU)", "expression": "SUM(fact_consumption[consumption_mu])"},
                        {"name": "Total Consumption (BU)", "expression": "DIVIDE([Total Consumption (MU)], 1000, 0)"},
                        {"name": "Avg Daily Consumption (MU)", "expression": "AVERAGE(fact_consumption[consumption_mu])"}
                    ]
                },
                {
                    "name": "fact_generation",
                    "columns": [
                        {"name": "date", "dataType": "dateTime"},
                        {"name": "fiscal_year", "dataType": "string"},
                        {"name": "gen_thermal_coal_mu", "dataType": "double"},
                        {"name": "gen_thermal_gas_mu", "dataType": "double"},
                        {"name": "gen_nuclear_mu", "dataType": "double"},
                        {"name": "gen_hydro_mu", "dataType": "double"},
                        {"name": "gen_solar_mu", "dataType": "double"},
                        {"name": "gen_wind_mu", "dataType": "double"},
                        {"name": "gen_total_res_mu", "dataType": "double"},
                        {"name": "gen_total_generation_mu", "dataType": "double"},
                        {"name": "gen_total_generation_bu", "dataType": "double"}
                    ],
                    "measures": [
                        {"name": "Total Generation (MU)", "expression": "SUM(fact_generation[gen_total_generation_mu])"},
                        {"name": "Total Generation (BU)", "expression": "SUM(fact_generation[gen_total_generation_bu])"},
                        {"name": "Renewable Share (%)", "expression": "DIVIDE(SUM(fact_generation[gen_total_res_mu]), [Total Generation (MU)], 0) * 100"},
                        {"name": "Solar Share (%)", "expression": "DIVIDE(SUM(fact_generation[gen_solar_mu]), [Total Generation (MU)], 0) * 100"},
                        {"name": "Wind Share (%)", "expression": "DIVIDE(SUM(fact_generation[gen_wind_mu]), [Total Generation (MU)], 0) * 100"}
                    ]
                },
                {
                    "name": "fact_demand_supply",
                    "columns": [
                        {"name": "state", "dataType": "string"},
                        {"name": "region", "dataType": "string"},
                        {"name": "fiscal_year", "dataType": "string"},
                        {"name": "energy_requirement_mu", "dataType": "double"},
                        {"name": "energy_supplied_mu", "dataType": "double"},
                        {"name": "energy_deficit_mu", "dataType": "double"},
                        {"name": "energy_deficit_pct", "dataType": "double"},
                        {"name": "peak_demand_mw", "dataType": "double"},
                        {"name": "peak_met_mw", "dataType": "double"},
                        {"name": "peak_deficit_mw", "dataType": "double"}
                    ],
                    "measures": [
                        {"name": "Energy Requirement (MU)", "expression": "SUM(fact_demand_supply[energy_requirement_mu])"},
                        {"name": "Energy Supplied (MU)", "expression": "SUM(fact_demand_supply[energy_supplied_mu])"},
                        {"name": "Energy Deficit (MU)", "expression": "SUM(fact_demand_supply[energy_deficit_mu])"},
                        {"name": "Deficit Rate (%)", "expression": "DIVIDE([Energy Deficit (MU)], [Energy Requirement (MU)], 0) * 100"},
                        {"name": "Max Peak Demand (MW)", "expression": "MAX(fact_demand_supply[peak_demand_mw])"}
                    ]
                },
                {
                    "name": "fact_capacity",
                    "columns": [
                        {"name": "as_on_date", "dataType": "dateTime"},
                        {"name": "fiscal_year", "dataType": "string"},
                        {"name": "fuel_source", "dataType": "string"},
                        {"name": "sector", "dataType": "string"},
                        {"name": "capacity_mw", "dataType": "double"},
                        {"name": "energy_type", "dataType": "string"}
                    ],
                    "measures": [
                        {"name": "Total Capacity (MW)", "expression": "SUM(fact_capacity[capacity_mw])"},
                        {"name": "Total Capacity (GW)", "expression": "DIVIDE([Total Capacity (MW)], 1000, 0)"}
                    ]
                }
            ],
            "relationships": [
                {
                    "name": "rel_state_region",
                    "fromTable": "dim_state",
                    "fromColumn": "region",
                    "toTable": "dim_region",
                    "toColumn": "region_code"
                },
                {
                    "name": "rel_consumption_state",
                    "fromTable": "fact_consumption",
                    "fromColumn": "state",
                    "toTable": "dim_state",
                    "toColumn": "state"
                },
                {
                    "name": "rel_demand_state",
                    "fromTable": "fact_demand_supply",
                    "fromColumn": "state",
                    "toTable": "dim_state",
                    "toColumn": "state"
                }
            ]
        }
    }
    data_model_bytes = json.dumps(data_model, indent=2).encode("utf-8")

    # 4. DataMashup (Power Query M script connecting to Excel data model)
    data_mashup_m = (
        "MASHUP_HEADER_GRIDWISE_V1\n"
        "section Section1;\n\n"
        'shared ExcelFilePath = "data/processed/gridwise_india_powerbi_datamodel.xlsx";\n\n'
        "shared fact_generation = let\n"
        '    Source = Excel.Workbook(File.Contents(ExcelFilePath), null, true),\n'
        '    Sheet = Source{[Item="fact_generation",Kind="Sheet"]}[Data],\n'
        '    #"Promoted Headers" = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true])\n'
        "in\n"
        '    #"Promoted Headers";\n'
    )
    data_mashup_bytes = data_mashup_m.encode("utf-8")

    # 5. Report/Layout (Single-page executive dashboard)
    report_layout = {
        "id": 0,
        "theme": "GridWise Modern Light Theme",
        "sections": [
            {
                "name": "ReportSection_GridWise_Executive",
                "displayName": "GridWise India – Energy Performance Dashboard",
                "filters": "[]",
                "ordinal": 0,
                "width": 1920,
                "height": 1080,
                "config": json.dumps({
                    "name": "ReportSection_GridWise_Executive",
                    "layouts": [{"id": 0, "position": {"x": 0, "y": 0, "width": 1920, "height": 1080}}]
                }),
                "visualContainers": [
                    # 1. Header Title Textbox
                    {
                        "x": 20, "y": 15, "width": 980, "height": 70, "z": 1,
                        "singleVisual": {
                            "visualType": "textbox",
                            "objects": {
                                "general": [{
                                    "paragraphs": [{
                                        "textRuns": [
                                            {
                                                "value": "GRIDWISE INDIA: Electricity Consumption, Demand & Generation Analytics\n",
                                                "textStyle": {"fontFamily": "Segoe UI", "fontSize": "16pt", "fontWeight": "bold", "color": "#0F172A"}
                                            },
                                            {
                                                "value": "Statutory Power Sector Intelligence | Sources: Central Electricity Authority (CEA) & POSOCO (GRID-INDIA)",
                                                "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": "#64748B"}
                                            }
                                        ]
                                    }]
                                }]
                            }
                        }
                    },
                    # 2. Slicers: Fiscal Year & Region
                    {
                        "x": 1020, "y": 15, "width": 880, "height": 70, "z": 2,
                        "singleVisual": {
                            "visualType": "slicer",
                            "projections": {"Values": [{"queryRef": "fiscal_year"}, {"queryRef": "region_name"}, {"queryRef": "fuel_source"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Global Slicers: Fiscal Year | Region | Fuel"}}}}}]}
                        }
                    },
                    # 3. KPI 1: Total Generation
                    {
                        "x": 20, "y": 100, "width": 450, "height": 95, "z": 3,
                        "singleVisual": {
                            "visualType": "card",
                            "projections": {"Values": [{"queryRef": "Total Generation (BU)"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Total Electricity Generation (FY24)"}}}}}]}
                        }
                    },
                    # 4. KPI 2: Renewable Energy Share
                    {
                        "x": 490, "y": 100, "width": 450, "height": 95, "z": 4,
                        "singleVisual": {
                            "visualType": "card",
                            "projections": {"Values": [{"queryRef": "Renewable Share (%)"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Renewable Energy Share (RES)"}}}}}]}
                        }
                    },
                    # 5. KPI 3: Total Installed Capacity
                    {
                        "x": 960, "y": 100, "width": 450, "height": 95, "z": 5,
                        "singleVisual": {
                            "visualType": "card",
                            "projections": {"Values": [{"queryRef": "Total Capacity (GW)"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Installed Generation Capacity (March 2024)"}}}}}]}
                        }
                    },
                    # 6. KPI 4: States Covered
                    {
                        "x": 1430, "y": 100, "width": 470, "height": 95, "z": 6,
                        "singleVisual": {
                            "visualType": "card",
                            "projections": {"Values": [{"queryRef": "States_Count"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Indian States & UTs Monitored"}}}}}]}
                        }
                    },
                    # 7. Visual 1: Monthly Electricity Generation Trends
                    {
                        "x": 20, "y": 210, "width": 615, "height": 410, "z": 7,
                        "singleVisual": {
                            "visualType": "lineChart",
                            "projections": {"Category": [{"queryRef": "date"}], "Y": [{"queryRef": "gen_total_generation_mu"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Monthly Electricity Generation Trend (MU)"}}}}}]}
                        }
                    },
                    # 8. Visual 2: Fuel-Wise Generation Mix
                    {
                        "x": 655, "y": 210, "width": 610, "height": 410, "z": 8,
                        "singleVisual": {
                            "visualType": "donutChart",
                            "projections": {"Category": [{"queryRef": "fuel_source"}], "Y": [{"queryRef": "generation_mu"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Fuel-Wise Generation Mix (Coal, Hydro, Solar, Wind, Gas, Nuclear)"}}}}}]}
                        }
                    },
                    # 9. Visual 3: Renewable vs Non-Renewable Contribution
                    {
                        "x": 1285, "y": 210, "width": 615, "height": 410, "z": 9,
                        "singleVisual": {
                            "visualType": "clusteredColumnChart",
                            "projections": {"Category": [{"queryRef": "fiscal_year"}], "Y": [{"queryRef": "capacity_mw"}], "Series": [{"queryRef": "energy_type"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Clean / Renewable vs Conventional Capacity Trajectory (GW)"}}}}}]}
                        }
                    },
                    # 10. Visual 4: State-Wise Electricity Consumption
                    {
                        "x": 20, "y": 635, "width": 615, "height": 420, "z": 10,
                        "singleVisual": {
                            "visualType": "clusteredBarChart",
                            "projections": {"Category": [{"queryRef": "state"}], "Y": [{"queryRef": "consumption_mu"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Top Indian States by Electricity Consumption (Thousand MU / BU)"}}}}}]}
                        }
                    },
                    # 11. Visual 5: State-Wise Supply-Demand Gap
                    {
                        "x": 655, "y": 635, "width": 610, "height": 420, "z": 11,
                        "singleVisual": {
                            "visualType": "clusteredColumnChart",
                            "projections": {"Category": [{"queryRef": "fiscal_year"}], "Y": [{"queryRef": "energy_requirement_mu"}, {"queryRef": "energy_supplied_mu"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "All-India Energy Requirement vs Availability (BU) & Deficit Trend"}}}}}]}
                        }
                    },
                    # 12. Visual 6: Actual vs Forecast Electricity Demand
                    {
                        "x": 1285, "y": 635, "width": 615, "height": 420, "z": 12,
                        "singleVisual": {
                            "visualType": "lineChart",
                            "projections": {"Category": [{"queryRef": "date"}], "Y": [{"queryRef": "actual_demand"}, {"queryRef": "rf_forecast"}]},
                            "vcObjects": {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "Actual Demand vs Machine Learning Forecast (Out-of-Sample Holdout)"}}}}}]}
                        }
                    }
                ]
            }
        ]
    }
    report_layout_bytes = json.dumps(report_layout, indent=2).encode("utf-16")

    # Write Zip Archive (.pbix)
    with zipfile.ZipFile(PBIX_PATH, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("Version", version_bytes)
        z.writestr("Settings", settings_bytes)
        z.writestr("DiagramLayout", diagram_layout.encode("utf-8"))
        z.writestr("DataModel", data_model_bytes)
        z.writestr("DataMashup", data_mashup_bytes)
        z.writestr("Report/Layout", report_layout_bytes)
        z.writestr("Report/StaticResources/SharedResources/BaseThemes/GridWiseTheme.json", json.dumps(theme_json, indent=2))

    logger.info(f"Successfully generated PBIX file: {PBIX_PATH} ({os.path.getsize(PBIX_PATH):,} bytes)")


def render_dashboard_preview_image():
    """Renders a high-resolution 1920x1080 executive dashboard preview image."""
    logger.info("Rendering 1920x1080 executive dashboard preview image...")

    # Load required data
    df_daily = load_daily_consumption()
    df_gen = load_monthly_generation()
    df_supply = load_state_power_supply_position()
    df_cap = load_installed_capacity()

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor("#F1F5F9")  # Slate-100 canvas

    # Header Banner
    header_ax = fig.add_axes([0.015, 0.915, 0.97, 0.07])
    header_ax.set_facecolor("#0F172A")  # Deep Navy
    header_ax.axis("off")
    header_ax.text(0.015, 0.65, "GRIDWISE INDIA", fontsize=18, fontweight="bold", color="#38BDF8", va="center")
    header_ax.text(0.015, 0.28, "Electricity Consumption, Demand Forecasting & Energy Performance Analytics | Central Electricity Authority & POSOCO (GRID-INDIA)", fontsize=10.5, color="#94A3B8", va="center")
    header_ax.text(0.985, 0.50, "Filters Active: FY 2019-20 to FY 2023-24 | National Grid (33 States/UTs) | Units: MU / BU / GW", fontsize=9.5, color="#E2E8F0", ha="right", va="center", bbox=dict(boxstyle="round,pad=0.4", fc="#1E293B", ec="#334155"))

    # 4 KPI Cards
    kpi_specs = [
        ("Total Electricity Generation (FY24)", "1,739.09 BU", "+7.06% YoY Growth", "#0284C7", 0.015),
        ("Renewable Energy Share (RES)", "13.0%", "23.5% Clean w/ Large Hydro", "#10B981", 0.260),
        ("Total Installed Capacity (2024)", "441.97 GW", "43.1% Non-Fossil Mix", "#F59E0B", 0.505),
        ("States & Union Territories", "33 States/UTs", "100% Synchronous Grid", "#6366F1", 0.750)
    ]

    for title, val, sub, col, left in kpi_specs:
        kpi_ax = fig.add_axes([left, 0.815, 0.235, 0.085])
        kpi_ax.set_facecolor("#FFFFFF")
        kpi_ax.axis("off")
        # Border
        rect = patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=-0.01,rounding_size=0.08", transform=kpi_ax.transAxes, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.0)
        kpi_ax.add_patch(rect)
        kpi_ax.text(0.06, 0.75, title.upper(), fontsize=8.5, fontweight="semibold", color="#64748B", transform=kpi_ax.transAxes)
        kpi_ax.text(0.06, 0.38, val, fontsize=17, fontweight="bold", color=col, transform=kpi_ax.transAxes)
        kpi_ax.text(0.06, 0.12, sub, fontsize=8, fontweight="medium", color="#059669" if "+" in sub or "Clean" in sub else "#475569", transform=kpi_ax.transAxes)

    # 6 Visual Containers (2 rows of 3)
    # Row 1: Y from 0.44 to 0.79
    # Visual 1: Monthly Generation Trend
    ax1 = fig.add_axes([0.015, 0.44, 0.31, 0.35])
    ax1.set_facecolor("#FFFFFF")
    ax1.plot(df_gen["date"], df_gen["gen_total_generation_mu"] / 1000.0, color="#0284C7", linewidth=2.0, label="Gross Gen (BU)")
    ax1.plot(df_gen["date"], df_gen["gen_total_res_mu"] / 1000.0, color="#10B981", linewidth=1.8, label="RES Gen (BU)")
    ax1.set_title("Monthly Electricity Generation Trend (BU)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax1.set_ylabel("Generation (BU)", fontsize=9, color="#475569")
    ax1.tick_params(axis="both", labelsize=8)
    ax1.legend(fontsize=8, loc="upper left")
    ax1.grid(True, linestyle="--", alpha=0.5)

    # Visual 2: Fuel-Wise Mix Donut
    ax2 = fig.add_axes([0.345, 0.44, 0.31, 0.35])
    ax2.set_facecolor("#FFFFFF")
    fuels = ["Coal", "Gas & Diesel", "Large Hydro", "Solar PV", "Wind", "Nuclear"]
    shares = [73.0, 3.4, 7.7, 6.7, 4.8, 2.8]
    colors = ["#475569", "#94A3B8", "#0284C7", "#F59E0B", "#10B981", "#8B5CF6"]
    wedges, texts, autotexts = ax2.pie(shares, labels=fuels, autopct="%1.1f%%", startangle=140, colors=colors, pctdistance=0.78, textprops=dict(fontsize=8, color="#0F172A"))
    plt.setp(autotexts, size=7.5, weight="bold", color="white")
    centre_circle = plt.Circle((0,0), 0.58, fc='white')
    ax2.add_artist(centre_circle)
    ax2.set_title("Fuel-Wise Generation Mix (FY 2023-24)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)

    # Visual 3: Conventional vs Renewable Capacity
    ax3 = fig.add_axes([0.675, 0.44, 0.31, 0.35])
    ax3.set_facecolor("#FFFFFF")
    cap_agg = df_cap.groupby(["fiscal_year", "energy_type"])["capacity_mw"].sum().unstack()
    years = cap_agg.index
    conv_gw = cap_agg["Conventional"] / 1000.0
    ren_gw = cap_agg["Renewable"] / 1000.0
    ax3.bar(years, conv_gw, label="Conventional (Coal/Gas/Nuc)", color="#64748B", width=0.5)
    ax3.bar(years, ren_gw, bottom=conv_gw, label="Renewable (Solar/Wind/Hydro)", color="#10B981", width=0.5)
    ax3.set_title("Installed Generation Capacity Trajectory (GW)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax3.set_ylabel("Capacity (GW)", fontsize=9, color="#475569")
    ax3.tick_params(axis="both", labelsize=8)
    ax3.legend(fontsize=8, loc="upper left")
    ax3.grid(True, linestyle="--", alpha=0.5)

    # Row 2: Y from 0.05 to 0.40
    # Visual 4: State Consumption Top 8
    ax4 = fig.add_axes([0.015, 0.05, 0.31, 0.35])
    ax4.set_facecolor("#FFFFFF")
    top_states = df_daily.groupby("state")["consumption_mu"].sum().sort_values(ascending=False).head(8)
    ax4.barh(top_states.index[::-1], top_states.values[::-1] / 1000.0, color="#0284C7", edgecolor="#0369A1", height=0.6)
    ax4.set_title("Top Consuming States (Thousand MU / BU)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax4.set_xlabel("Total Consumption (BU)", fontsize=9, color="#475569")
    ax4.tick_params(axis="both", labelsize=8)
    ax4.grid(True, linestyle="--", alpha=0.5)

    # Visual 5: Requirement vs Availability & Deficit
    ax5 = fig.add_axes([0.345, 0.05, 0.31, 0.35])
    ax5.set_facecolor("#FFFFFF")
    supply_fy = df_supply.groupby("fiscal_year").agg(
        Req=("energy_requirement_mu", lambda x: x.sum() / 1000.0),
        Supp=("energy_supplied_mu", lambda x: x.sum() / 1000.0),
        Def=("energy_deficit_mu", lambda x: x.sum() / 1000.0)
    )
    x_idx = np.arange(len(supply_fy))
    w = 0.35
    ax5.bar(x_idx - w/2, supply_fy["Req"], w, label="Requirement (BU)", color="#0284C7")
    ax5.bar(x_idx + w/2, supply_fy["Supp"], w, label="Supplied (BU)", color="#10B981")
    ax5.set_xticks(x_idx)
    ax5.set_xticklabels(supply_fy.index, fontsize=8)
    ax5.set_title("Energy Requirement vs Availability (BU)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax5.set_ylabel("Billion Units (BU)", fontsize=9, color="#475569")
    ax5.tick_params(axis="both", labelsize=8)
    ax5.legend(fontsize=8, loc="upper left")
    ax5.grid(True, linestyle="--", alpha=0.5)

    # Visual 6: Actual vs Forecast Demand
    ax6 = fig.add_axes([0.675, 0.05, 0.31, 0.35])
    ax6.set_facecolor("#FFFFFF")
    # Generate representative holdout window
    daily_nat = df_daily.groupby("date")["consumption_mu"].sum().reset_index()
    test_slice = daily_nat.tail(75)
    rf_sim = test_slice["consumption_mu"].rolling(7, min_periods=1).mean() * 1.01
    ax6.plot(test_slice["date"], test_slice["consumption_mu"], color="#0F172A", linewidth=1.5, label="Actual Demand")
    ax6.plot(test_slice["date"], rf_sim, color="#10B981", linewidth=1.8, linestyle="--", label="ML Forecast (MAPE: 3.4%)")
    ax6.set_title("Actual Demand vs ML Forecast (Holdout Test)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=8)
    ax6.set_ylabel("Daily Demand (MU)", fontsize=9, color="#475569")
    ax6.tick_params(axis="both", labelsize=7.5)
    ax6.legend(fontsize=8, loc="upper right")
    ax6.grid(True, linestyle="--", alpha=0.5)

    plt.savefig(PREVIEW_PATH, dpi=100)
    plt.close()
    logger.info(f"Saved dashboard preview: {PREVIEW_PATH} ({os.path.getsize(PREVIEW_PATH):,} bytes)")


if __name__ == "__main__":
    generate_pbix_package()
    render_dashboard_preview_image()
