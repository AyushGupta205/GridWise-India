# GridWise India – Technical & Analytical Methodology

## 1. Project Philosophy & Framework
GridWise India follows an enterprise analytics lifecycle:
1. **Data Governance & Acquisition:** Sourcing authentic datasets from official statutory repositories (CEA, POSOCO/GRID-INDIA, Ministry of Power, WRI) with complete provenance and metadata logging.
2. **Data Cleansing & Normalization:** Standardizing state topologies, temporal granularities, unit conventions (MU, BU, MW, GW), and verifying non-negative physical bounds.
3. **Relational Modeling & Warehousing:** Translating flat CSV feeds into an ANSI-compliant dimensional star schema in PostgreSQL (with SQLite embedded execution).
4. **Statistical Rigor & Hypothesis Testing:** Applying parametric statistical tests (Welch t-test, One-Way ANOVA, Pearson correlation) to validate observed variances.
5. **Machine Learning Demand Forecasting:** Constructing chronological train/test splits (80/20) and benchmarking regression and tree-based ensembles against persistence and seasonal baselines on MAE, RMSE, and MAPE.
6. **Executive Business Intelligence & DAX Engineering:** Designing an accessible 5-page light-theme dashboard with production-grade DAX measures.

---

## 2. Mathematical Formulations

### A. Compound Annual Growth Rate (CAGR)
$$\text{CAGR} = \left( \frac{\text{Value}_{\text{End}}}{\text{Value}_{\text{Start}}} \right)^{\frac{1}{n}} - 1$$
Where $n$ is the number of intervening financial years.

### B. Mean Absolute Percentage Error (MAPE)
$$\text{MAPE} = \frac{100\%}{n} \sum_{t=1}^{n} \left| \frac{y_t - \hat{y}_t}{y_t} \right|$$
Applied only where $y_t > 0$ to avoid mathematical singularity.

### C. Root Mean Squared Error (RMSE)
$$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{t=1}^{n} (y_t - \hat{y}_t)^2}$$

### D. Energy Deficit Percentage
$$\text{Deficit Rate (\%)} = \left( \frac{\max(0, \text{Energy Requirement} - \text{Energy Supplied})}{\text{Energy Requirement}} \right) \times 100$$
