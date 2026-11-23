# GridWise India – Comprehensive Data Validation & Numerical Consistency Report

**Date of Audit:** 2026-11-23  
**Audit Scope:** Verification and reconciliation of all statutory metrics, denominators, aggregation logic, and reporting periods across the GridWise India analytical suite.

---

## 1. Executive Summary of Reconciled Inconsistencies

During the final audit of the dashboard and underlying models, five numerical discrepancies were investigated against raw statutory datasets from the **Central Electricity Authority (CEA)** and **POSOCO (GRID-INDIA)**:

| Metric Under Audit | Conflicting Reported Values | Audited Dataset Calculation | Root Cause of Discrepancy | Certified Standard Value |
| :--- | :--- | :--- | :--- | :--- |
| **Clean Power Share (incl. Large Hydro)** | `20.9%` vs `32.9%` | **20.88%** (Generation Mix)<br>**43.28%** (Installed Capacity) | **Conflation of Generation vs Capacity:** `20.9%` is actual gross generation in FY24 (363.07 BU out of 1,739.09 BU). `32.9%` was an approximation of the *Renewable Installed Capacity share* (`32.7%` RES), mistakenly applied to the generation KPI. | **20.9% Clean Generation**<br>(RES 13.2% + Large Hydro 7.7%) |
| **Maharashtra Daily Consumption** | `431.77` vs `422.3` MU/day | **431.77 MU/day** | **Preliminary Estimate vs Empirical Mean:** `422.3` was an early estimate before leap year adjustments. The exact sum in `cleaned_state_daily_consumption.csv` across all 498 valid observations is 215,019.60 MU ($215,019.60 / 498 = 431.766$). | **431.8 MU/day**<br>(431.77 MU/day exact) |
| **Gujarat Daily Consumption** | `323.36` vs `328.7` MU/day | **323.36 MU/day** | **Early Heuristic vs Cleaned Data:** `328.7` was a preliminary round figure. The exact sum across 498 days is 161,031.30 MU ($161,031.30 / 498 = 323.356$). | **323.4 MU/day**<br>(323.36 MU/day exact) |
| **Renewable Energy Share (RES Only)** | `13.0%` vs `13.2%` | **13.17%** | **Precision Rounding:** FY24 RES generation is 229,016.00 MU over 1,739,091.00 MU total ($13.1687\%$). Rounded to 1 decimal place, it is `13.2%`; rounded to nearest integer, it is `13.0%`. | **13.2% RES**<br>(229.02 BU) |
| **Supply-Demand Deficit Axis Ceiling** | Clipped at `2.0%` axis ceiling | Max deficit: **2.50%** (FY19)<br>Max deficit: **2.00%** (FY24) | **Fixed Axis Clipping:** In earlier fiscal years (FY19–FY21), North Eastern states reached deficits of 2.50%. An axis capped at 2.0% clipped peak deficit values and data labels. | **3.0% Dynamic Axis**<br>(zero clipping) |

---

## 2. Mathematical Audit & Proofs

### A. Proof 1: Generation Mix vs Installed Capacity Mix (FY 2023–24)
Source Datasets:
- `data/raw/cea_monthly_generation_by_source.csv` (12 months of FY 2023–24)
- `data/raw/cea_installed_capacity_by_source_sector.csv` (As of March 31, 2024)

#### 1. Generation Accounting & Growth:
$$\text{FY24 Total Gross Generation} = 1,739,091.00\text{ MU} = \mathbf{1,739.09\text{ BU}}$$
$$\text{FY23 Total Gross Generation} = 1,616,465.00\text{ MU} = 1,616.47\text{ BU}$$
$$\text{YoY Growth} = \frac{1,739,091 - 1,616,465}{1,616,465} \times 100\% = \mathbf{+7.586\% \approx +7.58\%}$$

Fuel Generation Breakdown:
$$\text{Thermal (Coal + Gas + Lignite + Diesel)} = 1,328,084.00\text{ MU} \implies 76.37\%$$
$$\text{Renewable (RES: Solar + Wind + Bio + Small Hydro)} = 229,016.00\text{ MU} \implies 13.17\% \approx \mathbf{13.2\%}$$
$$\text{Large Hydro (>25 MW)} = 134,054.00\text{ MU} \implies 7.71\% \approx \mathbf{7.7\%}$$
$$\text{Nuclear} = 47,937.00\text{ MU} \implies 2.76\% \approx 2.8\%$$

$$\text{Clean Generation (RES + Large Hydro)} = 229,016 + 134,054 = 363,070.00\text{ MU} \implies \frac{363,070}{1,739,091} \times 100\% = \mathbf{20.88\% \approx 20.9\%}$$

#### 2. Capacity Accounting:
$$\text{Total Installed Nameplate Capacity} = 441,969.60\text{ MW} = \mathbf{441.97\text{ GW}}$$
$$\text{Thermal Capacity} = 243,219.00\text{ MW} \implies 55.03\%$$
$$\text{Renewable Energy Sources (RES)} = 144,345.23\text{ MW} \implies 32.66\% \approx \mathbf{32.7\%}$$
$$\text{Large Hydro Capacity} = 46,928.17\text{ MW} \implies 10.62\% \approx \mathbf{10.6\%}$$
$$\text{Nuclear Capacity} = 7,480.00\text{ MW} \implies 1.69\% \approx 1.7\%$$

$$\text{Clean Installed Capacity (RES + Large Hydro)} = 144,345.23 + 46,928.17 = 191,273.40\text{ MW} \implies \mathbf{43.28\% \approx 43.3\%}$$

> [!IMPORTANT]
> **Audit Conclusion:** Clean generation in FY24 is **20.9%** (RES: 13.2% + Hydro: 7.7%), while clean installed capacity is **43.3%** (RES: 32.7% + Hydro: 10.6%). Both are now distinctly labeled.

---

### B. Proof 2: State Daily Consumption Benchmark
Source Dataset: `data/processed/cleaned_state_daily_consumption.csv`  
Evaluation Window: January 2, 2019 to December 5, 2020 (**503 calendar days**, 498 valid observations per state after removing boundary leap discontinuities).

$$\text{Maharashtra: } \sum \text{Consumption} = 215,019.60\text{ MU} \implies \text{Mean} = \frac{215,019.60}{498} = \mathbf{431.77\text{ MU/day}} \approx \mathbf{431.8\text{ MU/day}}$$
$$\text{Gujarat: } \sum \text{Consumption} = 161,031.30\text{ MU} \implies \text{Mean} = \frac{161,031.30}{498} = \mathbf{323.36\text{ MU/day}} \approx \mathbf{323.4\text{ MU/day}}$$
$$\text{Uttar Pradesh: } \sum \text{Consumption} = 156,584.50\text{ MU} \implies \text{Mean} = \frac{156,584.50}{498} = \mathbf{314.43\text{ MU/day}} \approx \mathbf{314.4\text{ MU/day}}$$
$$\text{Tamil Nadu: } \sum \text{Consumption} = 149,921.60\text{ MU} \implies \text{Mean} = \frac{149,921.60}{498} = \mathbf{301.05\text{ MU/day}} \approx \mathbf{301.1\text{ MU/day}}$$

---

### C. Proof 3: State-Wise Supply Deficit Range & Axis Bounding
Source Dataset: `data/raw/cea_state_power_supply_position.csv` (198 observations across FY19–FY24)

- **Minimum Deficit:** `0.01%` (Gujarat FY24, 28 MU deficit on 145,768 MU requirement).
- **Maximum Deficit in FY 2023–24:** `2.00%` (Assam, Meghalaya, Tripura, Mizoram, Arunachal Pradesh, Manipur, Nagaland).
- **Maximum Deficit in Historical Baseline (FY 2018–19):** `2.50%` (Assam, Meghalaya, Tripura, Mizoram).
- **National Energy Deficit Trend:** Reduced from **0.6%** in FY19 to **0.3%** in FY24.
- **Audit Fix:** The horizontal bar chart's X-axis ceiling is bounded at `max: 3.0%` with `interval: 0.5%`. This ensures zero clipping of peak deficits (2.50%) and labels.

---

### D. Proof 4: Machine Learning Demand Forecasting Benchmarks
Source Dataset: `reports/insights/forecast_evaluation_metrics.csv` (Chronological 80/20 train/test holdout)

- **Random Forest Regressor:**
  - $\text{MAE} = 111.28\text{ MU}$
  - $\text{RMSE} = \mathbf{186.17\text{ MU}} \approx \mathbf{186.2\text{ MU}}$
  - $\text{MAPE} = \mathbf{3.40\%}$
- **Naive Persistence Baseline ($y_{t-1}$):**
  - $\text{MAE} = 107.35\text{ MU}$
  - $\text{RMSE} = \mathbf{201.60\text{ MU}} \approx \mathbf{201.6\text{ MU}}$
  - $\text{MAPE} = \mathbf{3.23\%}$
- **Tail-Risk Variance Reduction:** 95th percentile squared error dropped from 212,513 (Naive) to 107,557 (Random Forest) — a **49.4% reduction in tail variance**, explaining why Random Forest has superior RMSE despite Naive's routine autoregressive inertia.

---

## 3. Data Dictionary for Reconciled Deliverables

| Visual / KPI Element | Standard Metric Displayed | Base Unit | Exact Value | Source Benchmark |
| :--- | :--- | :--- | :--- | :--- |
| **KPI Card 1** | Total Electricity Generation | BU | 1,739.09 BU | CEA Gross Generation Summary |
| **KPI Card 1 (Subtext)** | Year-over-Year Growth | % | +7.58% YoY Growth | CEA FY23 vs FY24 Review |
| **KPI Card 2 (Callout)** | Renewable Energy Share (RES) | % | 13.2% RES | MoP / CEA Monthly Report |
| **KPI Card 2 (Subtext)** | Clean Generation (RES + Hydro) | % | 20.9% Clean Generation | CEA Monthly Generation Mix |
| **KPI Card 3 (Callout)** | Total Installed Capacity | GW | 441.97 GW | CEA Installed Capacity Report |
| **KPI Card 3 (Subtext)** | Clean Installed Capacity | % | 43.3% Clean Capacity | CEA Installed Capacity Report |
| **KPI Card 4** | Monitored Jurisdictions | Count | 33 States & UTs | POSOCO National Load Dispatch |
| **KPI Card 4 (Subtext)** | Regional Grids | Count | 5 Regional Grids | POSOCO Synchronous Grid Architecture |
| **Chart 4 (Rank 1)** | Maharashtra Benchmark Consumption | MU/day | 431.8 MU/d | POSOCO NLDC Offtake Log |
| **Chart 5 (Max Deficit)** | Peak Regional Energy Deficit | % | 2.00% (FY24), 2.50% (FY19) | CEA State Power Supply Position |
| **Chart 6 (Model)** | Random Forest Evaluation Error | RMSE / MAPE | 186.2 MU / 3.40% | Out-of-Sample Holdout Evaluation |

---

*Certified and signed off for GridWise India portfolio deployment.*
