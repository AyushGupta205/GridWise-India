/**
 * GridWise India - Power BI Report Visual Engine
 * Powered by Apache ECharts
 * Replicates native Microsoft Power BI Desktop executive visual styling.
 */

const ChartsEngine = (function () {
  let chart1 = null; // Monthly Generation Trend (BU)
  let chart2 = null; // Fuel-Wise Generation Mix (Donut)
  let chart3 = null; // Installed Capacity Trajectory (GW)
  let chart4 = null; // Top Consuming States
  let chart5 = null; // Supply-Demand Deficit Gap (%)
  let chart6 = null; // Actual Demand vs ML Forecast

  // Strict Power BI Enterprise Palette
  const PBI = {
    navy: '#0F2A4A',
    blue: '#0284C7',
    green: '#0D9488',
    amber: '#D97706',
    yellow: '#EAB308',
    hydro: '#0284C7',
    purple: '#6366F1',
    slate: '#334155',
    slateLight: '#94A3B8',
    red: '#E11D48',
    border: '#E2E8F0',
    gridLine: '#F1F5F9',
    font: '"Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif'
  };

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

  function debounce(func, wait) {
    let timeout;
    return function (...args) {
      clearTimeout(timeout);
      timeout = setTimeout(() => func.apply(this, args), wait);
    };
  }

  /**
   * Visual 1: Monthly Electricity Generation Trend (BU)
   */
  function renderChart1(data, filters) {
    let records = data.monthly_generation;
    if (filters.fiscalYear !== 'ALL') {
      records = records.filter(r => r.fiscal_year === filters.fiscalYear);
    }

    const dates = records.map(r => r.date.substring(0, 7)); // YYYY-MM
    const grossBU = records.map(r => Math.round((r.total_gen_mu / 1000.0) * 100) / 100);
    const resBU = records.map(r => Math.round((r.res_mu / 1000.0) * 100) / 100);
    const hydroBU = records.map(r => Math.round((r.hydro_mu / 1000.0) * 100) / 100);

    const option = {
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:4px;">Period: ${params[0].axisValue}</div>`;
          params.forEach(p => {
            str += `<div style="display:flex; justify-content:space-between; gap:14px; line-height:1.4;">
                      <span><span style="display:inline-block;width:7px;height:7px;border-radius:2px;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
                      <strong>${p.value.toFixed(2)} BU</strong>
                    </div>`;
          });
          return str;
        }
      },
      legend: {
        top: 2,
        right: 6,
        itemWidth: 12,
        itemHeight: 7,
        textStyle: { fontSize: 9.5, color: PBI.slate, fontFamily: PBI.font }
      },
      grid: { top: 24, right: 12, bottom: 20, left: 38 },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: dates,
        axisLine: { lineStyle: { color: PBI.border } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, interval: Math.ceil(dates.length / 7) }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { type: 'dashed', color: PBI.gridLine } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, formatter: val => `${val} BU` }
      },
      series: [
        {
          name: 'Gross Generation (BU)',
          type: 'line',
          smooth: true,
          showSymbol: false,
          lineStyle: { width: 2.2, color: PBI.blue },
          areaStyle: { opacity: 0.10, color: PBI.blue },
          data: grossBU
        },
        {
          name: 'Renewable RES (BU)',
          type: 'line',
          smooth: true,
          showSymbol: false,
          lineStyle: { width: 1.8, color: PBI.green },
          data: resBU
        },
        {
          name: 'Large Hydro (BU)',
          type: 'line',
          smooth: true,
          showSymbol: false,
          lineStyle: { width: 1.4, color: PBI.hydro, type: 'dashed' },
          data: hydroBU
        }
      ]
    };

    chart1.setOption(option, true);
  }

  /**
   * Visual 2: Fuel-Wise Generation Mix
   */
  function renderChart2(data, filters) {
    let records = data.monthly_generation;
    if (filters.fiscalYear !== 'ALL') {
      records = records.filter(r => r.fiscal_year === filters.fiscalYear);
    }

    const thermalCoal = records.reduce((acc, r) => acc + r.thermal_coal_mu, 0);
    const thermalGas = records.reduce((acc, r) => acc + r.thermal_gas_mu, 0);
    const hydro = records.reduce((acc, r) => acc + r.hydro_mu, 0);
    const solar = records.reduce((acc, r) => acc + r.solar_mu, 0);
    const wind = records.reduce((acc, r) => acc + r.wind_mu, 0);
    const nuclear = records.reduce((acc, r) => acc + r.nuclear_mu, 0);
    const total = thermalCoal + thermalGas + hydro + solar + wind + nuclear;

    const pieData = [
      { name: 'Thermal (Coal)', value: Math.round(thermalCoal), itemStyle: { color: PBI.slate } },
      { name: 'Gas & Diesel', value: Math.round(thermalGas), itemStyle: { color: PBI.slateLight } },
      { name: 'Large Hydro', value: Math.round(hydro), itemStyle: { color: PBI.hydro } },
      { name: 'Solar PV', value: Math.round(solar), itemStyle: { color: PBI.yellow } },
      { name: 'Wind', value: Math.round(wind), itemStyle: { color: PBI.green } },
      { name: 'Nuclear', value: Math.round(nuclear), itemStyle: { color: PBI.purple } }
    ];

    const option = {
      tooltip: {
        trigger: 'item',
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => `
          <div style="font-weight:700; margin-bottom:3px;">${params.name}</div>
          <div style="display:flex; justify-content:space-between; gap:12px;">
            <span>Generation:</span><strong>${(params.value / 1000).toFixed(2)} BU</strong>
          </div>
          <div style="display:flex; justify-content:space-between; gap:12px;">
            <span>Share:</span><strong>${params.percent.toFixed(1)}%</strong>
          </div>`
      },
      legend: {
        orient: 'vertical',
        right: 4,
        top: 'middle',
        itemWidth: 8,
        itemHeight: 8,
        textStyle: { fontSize: 9.5, color: PBI.slate, fontFamily: PBI.font },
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
          center: ['34%', '50%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 2,
            borderColor: '#FFFFFF',
            borderWidth: 1.5
          },
          label: { show: false },
          emphasis: {
            label: {
              show: true,
              fontSize: 10.5,
              fontWeight: 'bold',
              fontFamily: PBI.font,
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
   * Visual 3: Clean vs Conventional Installed Capacity Trajectory (GW)
   */
  function renderChart3(data, filters) {
    const years = ['2018-19', '2019-20', '2020-21', '2021-22', '2022-23', '2023-24'];
    const capRecords = data.installed_capacity;

    const convGW = [];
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

      convGW.push(Math.round(conv * 10) / 10);
      resGW.push(Math.round(res * 10) / 10);
      hydroGW.push(Math.round(hydro * 10) / 10);
    });

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:4px;">FY: ${params[0].axisValue}</div>`;
          let total = 0;
          params.forEach(p => {
            str += `<div style="display:flex; justify-content:space-between; gap:12px;">
                      <span><span style="display:inline-block;width:7px;height:7px;border-radius:2px;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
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
        right: 6,
        itemWidth: 10,
        itemHeight: 7,
        textStyle: { fontSize: 9.5, color: PBI.slate, fontFamily: PBI.font }
      },
      grid: { top: 24, right: 12, bottom: 20, left: 38 },
      xAxis: {
        type: 'category',
        data: years,
        axisLine: { lineStyle: { color: PBI.border } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { type: 'dashed', color: PBI.gridLine } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, formatter: val => `${val} GW` }
      },
      series: [
        {
          name: 'Thermal & Nuclear',
          type: 'bar',
          stack: 'cap',
          barMaxWidth: 20,
          color: PBI.slate,
          data: convGW
        },
        {
          name: 'Large Hydro',
          type: 'bar',
          stack: 'cap',
          color: PBI.hydro,
          data: hydroGW
        },
        {
          name: 'Renewable (RES)',
          type: 'bar',
          stack: 'cap',
          color: PBI.green,
          data: resGW
        }
      ]
    };

    chart3.setOption(option, true);
  }

  /**
   * Visual 4: Top Indian States by Electricity Consumption
   * Fixes state name truncation: left margin 105px
   */
  function renderChart4(data, filters) {
    const states = [...data.state_consumption];
    const top10 = states.slice(0, 10).reverse(); // top down

    const names = top10.map(s => s.state);
    const dailyValues = top10.map(s => s.mean_daily_mu);

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => {
          const p = params[0];
          const st = top10.find(s => s.state === p.name);
          return `<div style="font-weight:700; margin-bottom:3px;">${p.name} (${st.region} Region)</div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Daily Avg Consumption:</span><strong>${p.value.toFixed(2)} MU/day</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Benchmark Total:</span><strong>${(st.total_mu / 1000).toFixed(1)} BU</strong>
                  </div>`;
        }
      },
      grid: { top: 8, right: 40, bottom: 18, left: 105 },
      xAxis: {
        type: 'value',
        splitLine: { lineStyle: { type: 'dashed', color: PBI.gridLine } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font }
      },
      yAxis: {
        type: 'category',
        data: names,
        axisLine: { lineStyle: { color: PBI.border } },
        axisLabel: { color: PBI.navy, fontSize: 9, fontFamily: PBI.font, fontWeight: 500 }
      },
      series: [
        {
          name: 'Daily Consumption',
          type: 'bar',
          barMaxWidth: 13,
          data: dailyValues.map((val, idx) => {
            const isSelected = filters.state !== 'ALL' && names[idx] === filters.state;
            return {
              value: Math.round(val * 10) / 10,
              itemStyle: {
                color: isSelected ? PBI.amber : PBI.blue,
                borderRadius: [0, 2, 2, 0]
              }
            };
          }),
          label: {
            show: true,
            position: 'right',
            formatter: '{c}',
            fontSize: 8.5,
            fontFamily: PBI.font,
            color: PBI.slate
          }
        }
      ]
    };

    chart4.setOption(option, true);
  }

  /**
   * Visual 5: State-Wise Supply-Demand Deficit Gap (%)
   * Fixes clipping: max set to 3.0%, left margin set to 120px for long state names
   */
  function renderChart5(data, filters) {
    const records = data.state_supply;
    const targetFY = filters.fiscalYear !== 'ALL' ? filters.fiscalYear : '2023-24';
    let yrRecords = records.filter(r => r.fiscal_year === targetFY);

    if (filters.state !== 'ALL') {
      const match = yrRecords.find(r => r.state === filters.state);
      if (match) yrRecords = [match];
    } else {
      yrRecords = yrRecords.sort((a, b) => b.energy_deficit_pct - a.energy_deficit_pct).slice(0, 10).reverse();
    }

    const states = yrRecords.map(r => r.state);
    const deficitPcts = yrRecords.map(r => r.energy_deficit_pct);

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => {
          const p = params[0];
          const item = yrRecords.find(r => r.state === p.name);
          return `<div style="font-weight:700; margin-bottom:3px;">${p.name} (FY ${targetFY})</div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Requirement:</span><strong>${(item.energy_requirement_mu / 1000).toFixed(1)} BU</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px;">
                    <span>Supplied:</span><strong>${(item.energy_supplied_mu / 1000).toFixed(1)} BU</strong>
                  </div>
                  <div style="display:flex; justify-content:space-between; gap:12px; color:${item.energy_deficit_pct > 1 ? PBI.red : PBI.hydro};">
                    <span>Deficit Gap:</span><strong>${item.energy_deficit_pct.toFixed(2)}% (${item.energy_deficit_mu.toLocaleString()} MU)</strong>
                  </div>`;
        }
      },
      grid: { top: 8, right: 38, bottom: 18, left: 120 },
      xAxis: {
        type: 'value',
        max: 3.0, // Prevents clipping of deficits reaching up to 2.5%
        interval: 0.5,
        splitLine: { lineStyle: { type: 'dashed', color: PBI.gridLine } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, formatter: val => `${val}%` }
      },
      yAxis: {
        type: 'category',
        data: states,
        axisLine: { lineStyle: { color: PBI.border } },
        axisLabel: { color: PBI.navy, fontSize: 9, fontFamily: PBI.font, fontWeight: 500 }
      },
      series: [
        {
          name: 'Energy Deficit (%)',
          type: 'bar',
          barMaxWidth: 13,
          data: deficitPcts.map(val => ({
            value: Number(val.toFixed(2)),
            itemStyle: {
              color: val > 1.5 ? PBI.red : (val > 0.6 ? PBI.amber : PBI.hydro),
              borderRadius: [0, 2, 2, 0]
            }
          })),
          label: {
            show: true,
            position: 'right',
            formatter: '{c}%',
            fontSize: 8.5,
            fontFamily: PBI.font,
            color: PBI.slate
          }
        }
      ]
    };

    chart5.setOption(option, true);
  }

  /**
   * Visual 6: Actual Demand vs ML Forecast
   */
  function renderChart6(data, filters) {
    const fRecords = data.demand_forecast;
    const dates = fRecords.map(r => r.date);
    const actual = fRecords.map(r => r.actual);
    const rfForecast = fRecords.map(r => r.rf_forecast);
    const ridgeForecast = fRecords.map(r => r.ridge_forecast);
    const naive = fRecords.map(r => r.naive_baseline);

    const option = {
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#FFFFFF',
        borderColor: PBI.border,
        borderWidth: 1,
        padding: [6, 10],
        textStyle: { color: PBI.navy, fontFamily: PBI.font, fontSize: 10.5 },
        formatter: params => {
          let str = `<div style="font-weight:700; border-bottom:1px solid #E2E8F0; padding-bottom:3px; margin-bottom:4px;">Date: ${params[0].axisValue}</div>`;
          params.forEach(p => {
            str += `<div style="display:flex; justify-content:space-between; gap:12px; line-height:1.4;">
                      <span><span style="display:inline-block;width:7px;height:7px;border-radius:2px;background:${p.color};margin-right:5px;"></span>${p.seriesName}</span>
                      <strong>${Math.round(p.value).toLocaleString()} MU</strong>
                    </div>`;
          });
          return str;
        }
      },
      legend: {
        top: 2,
        right: 6,
        itemWidth: 12,
        itemHeight: 7,
        textStyle: { fontSize: 9.5, color: PBI.slate, fontFamily: PBI.font }
      },
      grid: { top: 24, right: 12, bottom: 20, left: 38 },
      xAxis: {
        type: 'category',
        data: dates,
        axisLine: { lineStyle: { color: PBI.border } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, interval: Math.ceil(dates.length / 6) }
      },
      yAxis: {
        type: 'value',
        min: 'dataMin',
        splitLine: { lineStyle: { type: 'dashed', color: PBI.gridLine } },
        axisLabel: { color: PBI.slate, fontSize: 9, fontFamily: PBI.font, formatter: val => `${val / 1000}k` }
      },
      series: [
        {
          name: 'Actual Demand',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 2.0, color: PBI.navy },
          data: actual
        },
        {
          name: 'Random Forest (MAPE: 3.4%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.8, color: PBI.green, type: 'dashed' },
          data: rfForecast
        },
        {
          name: 'Ridge (MAPE: 3.5%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.2, color: PBI.blue, type: 'dotted' },
          data: ridgeForecast
        },
        {
          name: 'Naive (MAPE: 3.2%)',
          type: 'line',
          showSymbol: false,
          lineStyle: { width: 1.0, color: PBI.slateLight, type: 'dashed' },
          data: naive
        }
      ]
    };

    chart6.setOption(option, true);
  }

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
