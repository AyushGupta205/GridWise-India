/**
 * GridWise India - Main Dashboard Controller
 * Orchestrates data loading, filter synchronisation, and chart lifecycle.
 */

document.addEventListener('DOMContentLoaded', async () => {
  let dataset = null;

  // 1. Data Ingestion: Prefer embedded JS global (zero CORS / works natively on file://),
  // fallback to async JSON fetch if served over HTTP.
  if (window.GRIDWISE_DATA) {
    dataset = window.GRIDWISE_DATA;
    console.log('GridWise India: Loaded dataset from window.GRIDWISE_DATA');
  } else {
    try {
      const response = await fetch('data/gridwise_data.json');
      dataset = await response.json();
      console.log('GridWise India: Loaded dataset from JSON fetch');
    } catch (err) {
      console.error('GridWise India: Failed to load dataset', err);
      showErrorMessage('Failed to load GridWise India dataset. Ensure data/gridwise_data.js or data/gridwise_data.json is accessible.');
      return;
    }
  }

  // 2. Initialize Charts Engine
  ChartsEngine.initCharts();

  // 3. Initialize Filters & State Manager
  FiltersManager.init(dataset, activeFilters => {
    // Re-render all charts on filter modification
    ChartsEngine.renderAll(dataset, activeFilters);
  });

  // 4. Initial Chart Render
  const initialFilters = FiltersManager.getState();
  ChartsEngine.renderAll(dataset, initialFilters);

  console.log('GridWise India: Dashboard initialization complete.');
});

function showErrorMessage(msg) {
  const container = document.querySelector('.dashboard-container');
  if (container) {
    const banner = document.createElement('div');
    banner.style.cssText = 'background:#FEE2E2;color:#991B1B;padding:12px;border-radius:6px;margin:10px;font-weight:600;';
    banner.textContent = msg;
    container.prepend(banner);
  }
}
