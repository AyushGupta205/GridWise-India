/**
 * GridWise India - Interactive Charts Engine
 * Powered by Apache ECharts
 * Manages rendering, themes, animations, tooltips, and dynamic filtering for all 6 visuals.
 */

const ChartsEngine = (function () {
  // Chart Instances
  let chart1 = null; // Monthly Generation Trends
  let chart2 = null; // Fuel-Wise Generation Mix
  let chart3 = null; // Installed Capacity Trajectory
  let chart4 = null; // Top Consuming States
  let chart5 = null; // State-Wise Supply-Demand Deficit
  let chart6 = null; // Actual Demand vs ML Forecast

  // Palette Constants
  const PALETTE = {
    navy: '#1A365D',
    teal: '#0D9488',
    amber: '#D97706',
    sky: '#0284C7',
    purple: '#7C3AED',
    slate: '#64748B',
    slateLight: '#94A3B8',
    red: '#EF4444',
    green: '#10B981',
    border: '#E2E8F0',
    gridLine: '#F1F5F9'
  };

  /**
   * Initializes all 6 ECharts instances on their DOM nodes.
   */
  function initCharts() {
    chart1 = echarts.init(document.getElementById('chart1_gen_trends'), null, { renderer: 'canvas' });
    chart2 = echarts.init(document.getElementById('chart2_fuel_mix'), null, { renderer: 'canvas' });
    chart3 = echarts.init(document.getElementById('chart3_capacity_traj'), null, { renderer: 'canvas' });
    chart4 = echarts.init(document.getElementById('chart4_top_states'), null, { renderer: 'canvas' });
    chart5 = echarts.init(document.getElementById('chart5_supply_gap'), null, { renderer: 'canvas' });
    chart6 = echarts.init(document.getElementById('chart6_demand_forecast'), null, { renderer: 'canvas' });

    window.addEventListener('resize', debounce(() => {
      chart1 && chart1.resize();
      chart2 && chart2.resize();
      chart3 && chart3.resize();
      chart4 && chart4.resize();
      chart5 && chart5.resize();
      chart6 && chart6.resize();
    }, 150));
  }

  /**
   * Debounce helper
   */
  function debounce(func, wait) {
    let timeout;
    return function (...args) {
      clearTimeout(timeout);
      timeout = setTimeout(() => func.apply(this, args), wait);
    };
  }

  /**
   * Chart 1: Monthly Electricity Generation Trends (Area/Line)
   */
  function renderChart1(data, filters) {
    let records = data.monthly_generation;
    if (filters.fiscalYear !== 'ALL') {
      records = records.filter(r => r.fiscal_year === filters.fiscalYear);
    }

    const dates = records.map(r => r.date.substring(0, 7)); // YYYY-MM
    const thermal = records.map(r => r.thermal_mu);
    const res = records.map(r => r.res_mu);
    const hydro = records.map(r => r.hydro_mu);
    const nuclear = records.map(r => r.nuclear_mu);
    const total = records.map(r => r.total_gen_mu);

    const series = [];

    if (filters.fuelSource === 'ALL' || filters.fuelSource === 'Thermal') {
      series.push({
        name: 'Thermal',
        type: 'line',
        stack: filters.fuelSource === 'ALL' ? 'Total' : null,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1.5, color: PALETTE.slate },
        areaStyle: { opacity: 0.25, color: PALETTE.slate },
        data: thermal
      });
    }

    if (filters.fuelSource === 'ALL' || filters.fuelSource === 'Hydro') {
      series.push({
        name: 'Hydro',
        type: 'line',
        stack: filters.fuelSource === 'ALL' ? 'Total' : null,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1.5, color: PALETTE.sky },
        areaStyle: { opacity: 0.35, color: PALETTE.sky },
        data: hydro
      });
    }

    if (filters.fuelSource === 'ALL' || filters.fuelSource === 'Renewable Energy (RES)') {
      series.push({
        name: 'RES (Solar/Wind)',
        type: 'line',
        stack: filters.fuelSource === 'ALL' ? 'Total' : null,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 2, color: PALETTE.teal },
        areaStyle: { opacity: 0.45, color: PALETTE.teal },
        data: res
      });
    }

    if (filters.fuelSource === 'ALL' || filters.fuelSource === 'Nuclear') {
      series.push({
        name: 'Nuclear',
        type: 'line',
        stack: filters.fuelSource === 'ALL' ? 'Total' : null,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1.5, color: PALETTE.purple },
        areaStyle: { opacity: 0.35, color: PALETTE.purple },
        data: nuclear
      });
    }

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross', label: { backgroundColor: PALETTE.navy } },
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: function (params) {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:3px;">Month: ${params[0].axisValue}</div>`;
          let sum = 0;
          params.forEach(p => {
            str += `<div style="display:flex; justify-content:space-between; gap:12px;">
                      <span><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
                      <strong>${p.value ? p.value.toLocaleString() : 0} MU</strong>
                    </div>`;
            sum += (p.value || 0);
          });
          str += `<div style="border-top:1px solid #E2E8F0; margin-top:3px; padding-top:2px; font-weight:700; display:flex; justify-content:space-between;">
                    <span>Total Displayed:</span><span>${Math.round(sum).toLocaleString()} MU</span>
                  </div>`;
          return str;
        }
      },
      legend: {
        top: 2,
        right: 4,
        itemWidth: 10,
        itemHeight: 8,
        textStyle: { fontSize: 10, color: '#64748B' }
      },
      grid: { top: 26, right: 12, bottom: 20, left: 45 },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: dates,
        axisLine: { lineStyle: { color: PALETTE.border } },
        axisLabel: { color: '#64748B', fontSize: 9.5, interval: Math.ceil(dates.length / 8) }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: PALETTE.gridLine } },
        axisLabel: { color: '#64748B', fontSize: 9.5, formatter: val => `${val / 1000}k` }
      },
      series: series
    };

    chart1.setOption(option, true);
  }

  /**
   * Chart 2: Fuel-Wise Generation Mix (Donut)
   */
  function renderChart2(data, filters) {
    let records = data.monthly_generation;
    if (filters.fiscalYear !== 'ALL') {
      records = records.filter(r => r.fiscal_year === filters.fiscalYear);
    }

    const thermalCoal = records.reduce((acc, r) => acc + r.thermal_coal_mu, 0);
    const thermalGas = records.reduce((acc, r) => acc + r.thermal_gas_mu, 0);
    const thermalLignite = records.reduce((acc, r) => acc + r.thermal_lignite_diesel_mu, 0);
    const hydro = records.reduce((acc, r) => acc + r.hydro_mu, 0);
    const solar = records.reduce((acc, r) => acc + r.solar_mu, 0);
    const wind = records.reduce((acc, r) => acc + r.wind_mu, 0);
    const otherRes = records.reduce((acc, r) => acc + r.other_res_mu, 0);
    const nuclear = records.reduce((acc, r) => acc + r.nuclear_mu, 0);

    const total = thermalCoal + thermalGas + thermalLignite + hydro + solar + wind + otherRes + nuclear;

    const pieData = [
      { name: 'Thermal (Coal)', value: Math.round(thermalCoal), itemStyle: { color: '#475569' } },
      { name: 'Thermal (Gas)', value: Math.round(thermalGas), itemStyle: { color: '#64748B' } },
      { name: 'Solar', value: Math.round(solar), itemStyle: { color: PALETTE.amber } },
      { name: 'Wind', value: Math.round(wind), itemStyle: { color: PALETTE.teal } },
      { name: 'Hydro (Large)', value: Math.round(hydro), itemStyle: { color: PALETTE.sky } },
      { name: 'Nuclear', value: Math.round(nuclear), itemStyle: { color: PALETTE.purple } },
      { name: 'Bio / Other RES', value: Math.round(otherRes), itemStyle: { color: '#059669' } }
    ];

    const option = {
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: params => `
          <div style="font-weight:700; margin-bottom:3px;">${params.name}</div>
          <div style="display:flex; justify-content:space-between; gap:10px;">
            <span>Generation:</span><strong>${params.value.toLocaleString()} MU</strong>
          </div>
          <div style="display:flex; justify-content:space-between; gap:10px;">
            <span>Share:</span><strong>${params.percent.toFixed(1)}%</strong>
          </div>`
      },
      legend: {
        orient: 'vertical',
        right: 4,
        top: 'middle',
        itemWidth: 8,
        itemHeight: 8,
        textStyle: { fontSize: 9.5, color: '#64748B' },
        formatter: name => {
          const item = pieData.find(d => d.name === name);
          const pct = total > 0 ? ((item.value / total) * 100).toFixed(1) : '0';
          return `${name} (${pct}%)`;
        }
      },
      series: [
        {
          name: 'Generation Mix',
          type: 'pie',
          radius: ['45%', '72%'],
          center: ['36%', '50%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 3,
            borderColor: '#FFFFFF',
            borderWidth: 1.5
          },
          label: {
            show: false
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 11,
              fontWeight: 'bold',
              formatter: '{b}\n{d}%'
            }
          },
          data: pieData
        }
      ]
    };

    chart2.setOption(option, true);
  }

  /**
   * Chart 3: Installed Generation Capacity Trajectory (Stacked Bar)
   */
  function renderChart3(data, filters) {
    const years = ['2018-19', '2019-20', '2020-21', '2021-22', '2022-23', '2023-24'];
    const capRecords = data.installed_capacity;

    const conventionalGW = [];
    const resGW = [];
    const hydroGW = [];

    years.forEach(yr => {
      const yrData = capRecords.filter(r => r.fiscal_year === yr);
      const conv = yrData
        .filter(r => r.fuel_source.startsWith('Thermal') || r.fuel_source === 'Nuclear')
        .reduce((sum, r) => sum + r.capacity_gw, 0);
      const res = yrData
        .filter(r => r.fuel_source.startsWith('RES'))
        .reduce((sum, r) => sum + r.capacity_gw, 0);
      const hydro = yrData
        .filter(r => r.fuel_source === 'Hydro')
        .reduce((sum, r) => sum + r.capacity_gw, 0);

      conventionalGW.push(Math.round(conv * 10) / 10);
      resGW.push(Math.round(res * 10) / 10);
      hydroGW.push(Math.round(hydro * 10) / 10);
    });

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: params => {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:3px;">FY: ${params[0].axisValue}</div>`;
          let total = 0;
          params.forEach(p => {
            str += `<div style="display:flex; justify-content:space-between; gap:12px;">
                      <span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
                      <strong>${p.value.toFixed(1)} GW</strong>
                    </div>`;
            total += p.value;
          });
          str += `<div style="border-top:1px solid #E2E8F0; margin-top:3px; padding-top:2px; font-weight:700; display:flex; justify-content:space-between;">
                    <span>Total Capacity:</span><span>${total.toFixed(1)} GW</span>
                  </div>`;
          return str;
        }
      },
      legend: {
        top: 2,
        right: 4,
        itemWidth: 10,
        itemHeight: 8,
        textStyle: { fontSize: 10, color: '#64748B' }
      },
      grid: { top: 26, right: 12, bottom: 20, left: 38 },
      xAxis: {
        type: 'category',
        data: years,
        axisLine: { lineStyle: { color: PALETTE.border } },
        axisLabel: { color: '#64748B', fontSize: 9.5 }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: PALETTE.gridLine } },
        axisLabel: { color: '#64748B', fontSize: 9.5, formatter: val => `${val} GW` }
      },
      series: [
        {
          name: 'Thermal & Nuclear',
          type: 'bar',
          stack: 'capacity',
          color: PALETTE.slate,
          barMaxWidth: 24,
          data: conventionalGW
        },
        {
          name: 'Large Hydro',
          type: 'bar',
          stack: 'capacity',
          color: PALETTE.sky,
          data: hydroGW
        },
        {
          name: 'Renewable (RES)',
          type: 'bar',
          stack: 'capacity',
          color: PALETTE.teal,
          data: resGW
        }
      ]
    };

    chart3.setOption(option, true);
  }

  /**
   * Chart 4: Top Electricity-Consuming States (Ranked Horizontal Bar)
   */
  function renderChart4(data, filters) {
    let states = [...data.state_consumption];
    
    // Top 10
    const top10 = states.slice(0, 10).reverse(); // Reverse for horizontal bar from top down

    const names = top10.map(s => s.state);
    const dailyValues = top10.map(s => s.mean_daily_mu);

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: params => {
          const p = params[0];
          const st = top10.find(s => s.state === p.name);
          return `<div style="font-weight:700; margin-bottom:3px;">${p.name} (${st.region})</div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Daily Avg Consumption:</span><strong>${p.value} MU/day</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Total Benchmark MU:</span><strong>${st.total_mu.toLocaleString()} MU</strong>
                  </div>`;
        }
      },
      grid: { top: 12, right: 35, bottom: 20, left: 95 },
      xAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: PALETTE.gridLine } },
        axisLabel: { color: '#64748B', fontSize: 9.5 }
      },
      yAxis: {
        type: 'category',
        data: names,
        axisLine: { lineStyle: { color: PALETTE.border } },
        axisLabel: { color: '#1E293B', fontSize: 9.5, fontWeight: 500 }
      },
      series: [
        {
          name: 'Daily Consumption',
          type: 'bar',
          barMaxWidth: 14,
          data: dailyValues.map((val, idx) => {
            const isSelected = filters.state !== 'ALL' && names[idx] === filters.state;
            return {
              value: val,
              itemStyle: {
                color: isSelected ? PALETTE.amber : (idx >= 7 ? PALETTE.navy : PALETTE.sky),
                borderRadius: [0, 3, 3, 0]
              }
            };
          }),
          label: {
            show: true,
            position: 'right',
            formatter: '{c}',
            fontSize: 9,
            color: '#64748B'
          }
        }
      ]
    };

    chart4.setOption(option, true);
  }

  /**
   * Chart 5: State-Wise Supply-Demand Deficit Gap (Ranked Horizontal Bar)
   */
  function renderChart5(data, filters) {
    let records = data.state_supply;
    const targetFY = filters.fiscalYear !== 'ALL' ? filters.fiscalYear : '2023-24';
    let yrRecords = records.filter(r => r.fiscal_year === targetFY);

    // If state filtered
    if (filters.state !== 'ALL') {
      const match = yrRecords.find(r => r.state === filters.state);
      if (match) {
        yrRecords = [match];
      }
    } else {
      // Sort by highest deficit percentage and take top 10
      yrRecords = yrRecords.sort((a, b) => b.energy_deficit_pct - a.energy_deficit_pct).slice(0, 10).reverse();
    }

    const states = yrRecords.map(r => r.state);
    const deficitPcts = yrRecords.map(r => r.energy_deficit_pct);

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: params => {
          const p = params[0];
          const item = yrRecords.find(r => r.state === p.name);
          return `<div style="font-weight:700; margin-bottom:3px;">${p.name} (${targetFY})</div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Requirement:</span><strong>${item.energy_requirement_mu.toLocaleString()} MU</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Supplied:</span><strong>${item.energy_supplied_mu.toLocaleString()} MU</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px; color:${item.energy_deficit_pct > 1 ? PALETTE.red : PALETTE.teal};">
                    <span>Deficit Gap:</span><strong>${item.energy_deficit_pct}% (${item.energy_deficit_mu.toLocaleString()} MU)</strong>
                  </div>`;
        }
      },
      grid: { top: 12, right: 35, bottom: 20, left: 105 },
      xAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: PALETTE.gridLine } },
        axisLabel: { color: '#64748B', fontSize: 9.5, formatter: val => `${val}%` }
      },
      yAxis: {
        type: 'category',
        data: states,
        axisLine: { lineStyle: { color: PALETTE.border } },
        axisLabel: { color: '#1E293B', fontSize: 9.5, fontWeight: 500 }
      },
      series: [
        {
          name: 'Energy Deficit (%)',
          type: 'bar',
          barMaxWidth: 14,
          data: deficitPcts.map(val => ({
            value: val,
            itemStyle: {
              color: val > 2.0 ? PALETTE.red : (val > 0.8 ? PALETTE.amber : PALETTE.teal),
              borderRadius: [0, 3, 3, 0]
            }
          })),
          label: {
            show: true,
            position: 'right',
            formatter: '{c}%',
            fontSize: 9,
            color: '#64748B'
          }
        }
      ]
    };

    chart5.setOption(option, true);
  }

  /**
   * Chart 6: Actual Demand vs ML Forecast (Evaluation Series + CI)
   */
  function renderChart6(data, filters) {
    const fRecords = data.demand_forecast;
    const dates = fRecords.map(r => r.date);
    const actual = fRecords.map(r => r.actual);
    const rfForecast = fRecords.map(r => r.rf_forecast);
    const ridgeForecast = fRecords.map(r => r.ridge_forecast);
    const naive = fRecords.map(r => r.naive_baseline);
    const ciUpper = fRecords.map(r => r.ci_upper);
    const ciLower = fRecords.map(r => r.ci_lower);

    const option = {
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: PALETTE.border,
        textStyle: { color: '#1E293B', fontSize: 11 },
        formatter: params => {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:3px;">Date: ${params[0].axisValue}</div>`;
          params.forEach(p => {
            if (p.seriesName.includes('CI')) return;
            str += `<div style="display:flex; justify-content:space-between; gap:12px;">
                      <span><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
                      <strong>${Math.round(p.value).toLocaleString()} MU</strong>
                    </div>`;
          });
          return str;
        }
      },
      legend: {
        top: 2,
        right: 4,
        itemWidth: 10,
        itemHeight: 8,
        textStyle: { fontSize: 9.5, color: '#64748B' }
      },
      grid: { top: 26, right: 12, bottom: 20, left: 45 },
      xAxis: {
        type: 'category',
        data: dates,
        axisLine: { lineStyle: { color: PALETTE.border } },
        axisLabel: { color: '#64748B', fontSize: 9.5, interval: Math.ceil(dates.length / 6) }
      },
      yAxis: {
        type: 'value',
        min: 'dataMin',
        splitLine: { lineStyle: { color: PALETTE.gridLine } },
        axisLabel: { color: '#64748B', fontSize: 9.5, formatter: val => `${val / 1000}k` }
      },
      series: [
        {
          name: 'Actual Demand',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 2, color: PALETTE.navy },
          data: actual
        },
        {
          name: 'Random Forest (MAPE: 3.4%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.8, color: PALETTE.green, type: 'dashed' },
          data: rfForecast
        },
        {
          name: 'Ridge (MAPE: 3.5%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.2, color: PALETTE.sky, type: 'dotted' },
          data: ridgeForecast
        },
        {
          name: 'Naive (MAPE: 3.2%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.0, color: PALETTE.slateLight, type: 'dashed' },
          data: naive
        }
      ]
    };

    chart6.setOption(option, true);
  }

  /**
   * Master render method
   */
  function renderAll(data, filters) {
    renderChart1(data, filters);
    renderChart2(data, filters);
    renderChart3(data, filters);
    renderChart4(data, filters);
    renderChart5(data, filters);
    renderChart6(data, filters);
  }

  return {
    initCharts,
    renderAll
  };
})();
