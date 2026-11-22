"""
GridWise India - Automated Tests for Interactive HTML Dashboard
Validates file presence, data model consistency, DOM integrity,
and headless browser rendering with zero console errors.
"""

import os
import json
import pytest

DASHBOARD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard"))
DATA_JSON = os.path.join(DASHBOARD_DIR, "data", "gridwise_data.json")
DATA_JS = os.path.join(DASHBOARD_DIR, "data", "gridwise_data.js")
INDEX_HTML = os.path.join(DASHBOARD_DIR, "index.html")
PREVIEW_PNG = os.path.join(DASHBOARD_DIR, "GridWise_Dashboard_Preview.png")


class TestDashboardAssets:
    """Verifies that all required frontend and data assets exist and are non-empty."""

    def test_core_files_exist(self):
        assert os.path.exists(INDEX_HTML), "index.html missing"
        assert os.path.exists(os.path.join(DASHBOARD_DIR, "css", "style.css")), "style.css missing"
        assert os.path.exists(os.path.join(DASHBOARD_DIR, "js", "charts.js")), "charts.js missing"
        assert os.path.exists(os.path.join(DASHBOARD_DIR, "js", "filters.js")), "filters.js missing"
        assert os.path.exists(os.path.join(DASHBOARD_DIR, "js", "dashboard.js")), "dashboard.js missing"
        assert os.path.exists(os.path.join(DASHBOARD_DIR, "js", "echarts.min.js")), "echarts.min.js missing"
        assert os.path.exists(DATA_JSON), "gridwise_data.json missing"
        assert os.path.exists(DATA_JS), "gridwise_data.js missing"
        assert os.path.exists(PREVIEW_PNG), "Preview image missing"

    def test_preview_image_dimensions(self):
        from PIL import Image
        im = Image.open(PREVIEW_PNG)
        assert im.size == (1920, 1080), f"Expected 1920x1080 preview, got {im.size}"


class TestDashboardDataIntegrity:
    """Validates that underlying JSON dataset matches audited official figures."""

    @pytest.fixture(autouse=True)
    def load_data(self):
        with open(DATA_JSON, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_generation_kpis(self):
        meta = self.data["metadata"]["metrics_summary"]
        assert meta["fy24_generation_bu"] == 1739.09, "FY24 generation must be 1,739.09 BU"
        assert meta["fy24_installed_capacity_gw"] == 441.97, "Installed capacity must be 441.97 GW"
        assert meta["total_states"] == 33, "Total states must be 33"

    def test_monthly_generation_coverage(self):
        records = self.data["monthly_generation"]
        assert len(records) == 60, f"Expected 60 months (FY20-FY24), got {len(records)}"
        fy24_gen = sum(r["total_gen_mu"] for r in records if r["fiscal_year"] == "2023-24")
        assert round(fy24_gen, 2) == 1739091.00, f"Expected 1739091 MU, got {fy24_gen}"

    def test_supply_deficit_records(self):
        records = self.data["state_supply"]
        assert len(records) > 0
        fy24_states = [r for r in records if r["fiscal_year"] == "2023-24"]
        assert len(fy24_states) == 33, f"Expected 33 states for FY24, got {len(fy24_states)}"

    def test_forecast_series(self):
        forecast = self.data["demand_forecast"]
        assert len(forecast) == 97, f"Expected 97 out-of-sample forecast days, got {len(forecast)}"
        for pt in forecast:
            assert "actual" in pt and "rf_forecast" in pt and "ci_lower" in pt and "ci_upper" in pt
            assert pt["ci_lower"] <= pt["rf_forecast"] <= pt["ci_upper"]


class TestDashboardHeadlessBrowser:
    """Validates browser rendering, zero console errors, and zero vertical scrollbar at 1920x1080."""

    def test_headless_rendering(self):
        from selenium import webdriver
        from selenium.webdriver.edge.options import Options as EdgeOptions

        options = EdgeOptions()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")

        driver = webdriver.Edge(options=options)
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": 1920,
            "height": 1080,
            "deviceScaleFactor": 1,
            "mobile": False
        })

        html_uri = "file:///" + INDEX_HTML.replace("\\", "/")
        driver.get(html_uri)

        # Check browser console logs
        logs = driver.get_log("browser")
        error_logs = [l for l in logs if l["level"] == "SEVERE"]
        assert len(error_logs) == 0, f"Found severe console errors: {error_logs}"

        # Check DOM element visibility
        for chart_id in [
            "chart1_gen_trends", "chart2_fuel_mix", "chart3_capacity_traj",
            "chart4_top_states", "chart5_supply_gap", "chart6_demand_forecast"
        ]:
            elem = driver.find_element("id", chart_id)
            assert elem is not None, f"Chart container #{chart_id} missing in DOM"

        # Check strict 100vh constraint
        scroll_h = driver.execute_script("return document.documentElement.scrollHeight")
        client_h = driver.execute_script("return document.documentElement.clientHeight")
        assert scroll_h <= client_h, f"Vertical scrollbar detected at 1920x1080: scrollHeight={scroll_h} > clientHeight={client_h}"

        driver.quit()
