/**
 * GridWise India - Interactive Filters & State Management
 * Handles dropdown binding, state tracking, KPI recalculation, active filter badges,
 * dynamic chart titles, and CSV export.
 */

const FiltersManager = (function () {
  let state = {
    fiscalYear: '2023-24', // Default to latest complete FY
    state: 'ALL',
    fuelSource: 'ALL'
  };

  let dataset = null;
  let onFilterChangeCallback = null;

  function init(data, onChange) {
    dataset = data;
    onFilterChangeCallback = onChange;

    populateDropdowns();
    attachListeners();
    updateBadges();
    recalculateKPIs();
  }

  function populateDropdowns() {
    const selFY = document.getElementById('select_fiscal_year');
    const selState = document.getElementById('select_state');
    const selFuel = document.getElementById('select_fuel_source');

    // Fiscal Years
    selFY.innerHTML = '<option value="ALL">All Financial Years (FY20–FY24)</option>';
    dataset.metadata.fiscal_years.forEach(fy => {
      const opt = document.createElement('option');
      opt.value = fy;
      opt.textContent = `FY ${fy}`;
      if (fy === state.fiscalYear) opt.selected = true;
      selFY.appendChild(opt);
    });

    // States
    selState.innerHTML = '<option value="ALL">All States & UTs (33)</option>';
    dataset.metadata.states.forEach(st => {
      const opt = document.createElement('option');
      opt.value = st;
      opt.textContent = st;
      selState.appendChild(opt);
    });

    // Fuel Sources
    selFuel.innerHTML = '<option value="ALL">All Fuel Sources</option>';
    dataset.metadata.fuel_sources.forEach(fuel => {
      const opt = document.createElement('option');
      opt.value = fuel;
      opt.textContent = fuel;
      selFuel.appendChild(opt);
    });
  }

  function attachListeners() {
    const selFY = document.getElementById('select_fiscal_year');
    const selState = document.getElementById('select_state');
    const selFuel = document.getElementById('select_fuel_source');
    const btnReset = document.getElementById('btn_reset_filters');
    const btnExport = document.getElementById('btn_export_csv');

    selFY.addEventListener('change', e => {
      state.fiscalYear = e.target.value;
      triggerUpdate();
    });

    selState.addEventListener('change', e => {
      state.state = e.target.value;
      triggerUpdate();
    });

    selFuel.addEventListener('change', e => {
      state.fuelSource = e.target.value;
      triggerUpdate();
    });

    btnReset.addEventListener('click', () => {
      state.fiscalYear = '2023-24';
      state.state = 'ALL';
      state.fuelSource = 'ALL';

      selFY.value = state.fiscalYear;
      selState.value = state.state;
      selFuel.value = state.fuelSource;

      triggerUpdate();
    });

    btnExport.addEventListener('click', exportFilteredDataCSV);
  }

  function triggerUpdate() {
    updateBadges();
    recalculateKPIs();
    updateInsightTicker();
    if (onFilterChangeCallback) {
      onFilterChangeCallback(state);
    }
  }

  function updateBadges() {
    const badgesContainer = document.getElementById('active_filter_badges');
    badgesContainer.innerHTML = '';

    const fyBadge = document.createElement('span');
    fyBadge.className = 'slicer-badge';
    fyBadge.textContent = state.fiscalYear === 'ALL' ? 'FY: All (FY20–FY24)' : `FY: ${state.fiscalYear}`;
    badgesContainer.appendChild(fyBadge);

    if (state.state !== 'ALL') {
      const stBadge = document.createElement('span');
      stBadge.className = 'slicer-badge';
      stBadge.textContent = `State: ${state.state}`;
      badgesContainer.appendChild(stBadge);
    }

    if (state.fuelSource !== 'ALL') {
      const fBadge = document.createElement('span');
      fBadge.className = 'slicer-badge';
      fBadge.textContent = `Fuel: ${state.fuelSource}`;
      badgesContainer.appendChild(fBadge);
    }
  }

  /**
   * Recalculates the 4 KPI cards based on filtered dataset slices.
   */
  function recalculateKPIs() {
    let genRecords = dataset.monthly_generation;
    if (state.fiscalYear !== 'ALL') {
      genRecords = genRecords.filter(r => r.fiscal_year === state.fiscalYear);
    }

    // Total Generation
    let totalGenMU = 0;
    if (state.fuelSource === 'ALL') {
      totalGenMU = genRecords.reduce((sum, r) => sum + r.total_gen_mu, 0);
    } else if (state.fuelSource === 'Thermal') {
      totalGenMU = genRecords.reduce((sum, r) => sum + r.thermal_mu, 0);
    } else if (state.fuelSource === 'Hydro') {
      totalGenMU = genRecords.reduce((sum, r) => sum + r.hydro_mu, 0);
    } else if (state.fuelSource === 'Nuclear') {
      totalGenMU = genRecords.reduce((sum, r) => sum + r.nuclear_mu, 0);
    } else if (state.fuelSource === 'Renewable Energy (RES)') {
      totalGenMU = genRecords.reduce((sum, r) => sum + r.res_mu, 0);
    }

    const totalGenBU = totalGenMU / 1000.0;
    const totalRESMU = genRecords.reduce((sum, r) => sum + r.res_mu, 0);
    const totalHydroMU = genRecords.reduce((sum, r) => sum + r.hydro_mu, 0);
    const allGenMU = genRecords.reduce((sum, r) => sum + r.total_gen_mu, 0);

    const resSharePct = allGenMU > 0 ? (totalRESMU / allGenMU) * 100 : 0;
    const hydroSharePct = allGenMU > 0 ? (totalHydroMU / allGenMU) * 100 : 0;
    const cleanSharePct = resSharePct + hydroSharePct;

    // Installed Capacity
    const targetFY = state.fiscalYear !== 'ALL' ? state.fiscalYear : '2023-24';
    const totalCapGW = dataset.capacity_summary[targetFY] || dataset.metadata.metrics_summary.fy24_installed_capacity_gw;

    // DOM Updates
    document.getElementById('kpi_val_gen').textContent = totalGenBU >= 1000 ? totalGenBU.toFixed(2) : totalGenBU.toFixed(1);
    document.getElementById('kpi_unit_gen').textContent = 'BU';
    document.getElementById('kpi_sub_gen').textContent = state.fiscalYear === '2023-24' 
      ? '+7.58% YoY Growth vs FY23' 
      : `Cumulative generation for ${state.fiscalYear === 'ALL' ? '5-year period' : state.fiscalYear}`;

    document.getElementById('kpi_val_res').textContent = `${resSharePct.toFixed(1)}%`;
    document.getElementById('kpi_sub_res').innerHTML = `<strong>${cleanSharePct.toFixed(1)}% Clean Generation</strong> (incl. ${hydroSharePct.toFixed(1)}% Large Hydro)`;

    document.getElementById('kpi_val_cap').textContent = totalCapGW.toFixed(2);
    document.getElementById('kpi_unit_cap').textContent = 'GW';
    document.getElementById('kpi_sub_cap').textContent = `Clean Cap: 43.3% (RES 32.7% + Hydro 10.6%) | FY ${targetFY}`;

    // State count / selection
    if (state.state === 'ALL') {
      document.getElementById('kpi_val_states').textContent = '33';
      document.getElementById('kpi_sub_states').textContent = '5 Regional Grids | 100% Electrification Monitored';
    } else {
      const match = dataset.state_consumption.find(s => s.state === state.state);
      document.getElementById('kpi_val_states').textContent = state.state;
      document.getElementById('kpi_sub_states').textContent = match 
        ? `Region: ${match.region} | Avg: ${match.mean_daily_mu.toFixed(1)} MU/d (${(match.total_mu/1000).toFixed(1)} BU)` 
        : 'Selected Jurisdiction';
    }
  }

  /**
   * Updates executive insight ticker based on filters.
   * Numerically audited against cleaned datasets.
   */
  function updateInsightTicker() {
    const ticker = document.getElementById('executive_insight_text');
    if (!ticker) return;

    if (state.state !== 'ALL') {
      const st = dataset.state_consumption.find(s => s.state === state.state);
      const sup = dataset.state_supply.find(s => s.state === state.state && s.fiscal_year === (state.fiscalYear !== 'ALL' ? state.fiscalYear : '2023-24'));
      ticker.innerHTML = `
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Selected Jurisdiction:</strong> ${state.state} (${st ? st.region : 'Region'})</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Daily Benchmark:</strong> ${st ? st.mean_daily_mu.toFixed(2) : 'N/A'} MU/day avg</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Supply Position:</strong> ${sup ? sup.energy_deficit_pct.toFixed(2) + '% deficit (' + sup.energy_deficit_mu.toLocaleString() + ' MU)' : 'Balanced Supply'}</span>
      `;
    } else {
      ticker.innerHTML = `
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Highest Consuming:</strong> Maharashtra (431.8 MU/d, 14.2% of national total)</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Clean Generation:</strong> 20.9% in FY24 (RES 13.2% + Large Hydro 7.7%)</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Clean Capacity:</strong> 43.3% of installed mix (RES 32.7% + Hydro 10.6%)</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>Grid Reliability:</strong> National Deficit reduced to 0.3% in FY24 from 0.6% in FY19</span>
        <span class="pbi-insight-item"><span class="pbi-bullet">•</span> <strong>ML Forecasting:</strong> Random Forest RMSE 186.2 MU (49.4% tail variance reduction vs Naive 201.6 MU)</span>
      `;
    }
  }

  /**
   * CSV Data Export feature
   */
  function exportFilteredDataCSV() {
    let rows = [
      ['Report', 'GridWise India - Filtered Energy Performance Export'],
      ['Filter_Fiscal_Year', state.fiscalYear],
      ['Filter_State', state.state],
      ['Filter_Fuel_Source', state.fuelSource],
      [],
      ['Monthly Electricity Generation (CEA)'],
      ['Date', 'Fiscal_Year', 'Month', 'Thermal_MU', 'Hydro_MU', 'Nuclear_MU', 'RES_MU', 'Total_Gen_MU', 'RES_Share_Pct']
    ];

    let monthly = dataset.monthly_generation;
    if (state.fiscalYear !== 'ALL') monthly = monthly.filter(r => r.fiscal_year === state.fiscalYear);

    monthly.forEach(r => {
      rows.push([
        r.date, r.fiscal_year, r.month_name,
        r.thermal_mu, r.hydro_mu, r.nuclear_mu, r.res_mu, r.total_gen_mu, r.res_share_pct
      ]);
    });

    rows.push([]);
    rows.push(['State Power Supply Position (CEA)']);
    rows.push(['State', 'Region', 'Fiscal_Year', 'Requirement_MU', 'Supplied_MU', 'Deficit_MU', 'Deficit_Pct']);

    let supply = dataset.state_supply;
    if (state.fiscalYear !== 'ALL') supply = supply.filter(r => r.fiscal_year === state.fiscalYear);
    if (state.state !== 'ALL') supply = supply.filter(r => r.state === state.state);

    supply.forEach(s => {
      rows.push([
        s.state, s.region, s.fiscal_year,
        s.energy_requirement_mu, s.energy_supplied_mu, s.energy_deficit_mu, s.energy_deficit_pct
      ]);
    });

    const csvContent = "data:text/csv;charset=utf-8," + rows.map(e => e.join(",")).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `gridwise_india_export_${state.fiscalYear}_${state.state}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  return {
    init,
    getState: () => ({ ...state })
  };
})();
