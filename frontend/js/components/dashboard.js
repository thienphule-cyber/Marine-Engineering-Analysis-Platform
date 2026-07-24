/**
 * Dashboard Component
 * Renders the KPI summary row, module summary panels, and the
 * active design selector strip on the dashboard overview page.
 */

/**
 * Initialize the full dashboard into a grid container.
 * @param {HTMLElement} gridEl - element with class "dashboard-grid"
 * @param {object} state
 * @param {Array<object>} state.designs
 * @param {string} state.activeDesignId
 * @param {Array<object>} state.modules - module summary data
 */
export function initDashboard(gridEl, state) {
  gridEl.innerHTML = '';

  if (!state.designs || state.designs.length === 0) {
    gridEl.appendChild(buildEmptyState());
    return;
  }

  gridEl.appendChild(
    buildActiveDesignStrip(state.designs, state.activeDesignId, (newId) => {
      gridEl.dispatchEvent(
        new CustomEvent('dashboard:design-changed', { detail: { designId: newId }, bubbles: true })
      );
    })
  );

  gridEl.appendChild(buildKpiRow(state.kpis || []));

  state.modules.forEach((module) => {
    gridEl.appendChild(buildModulePanel(module));
  });
}

/**
 * Build the KPI summary row.
 * @param {Array<{label: string, value: string|number, unit?: string, delta?: number, variant?: string}>} kpis
 * @returns {HTMLElement}
 */
function buildKpiRow(kpis) {
  const row = document.createElement('div');
  row.className = 'kpi-row';

  kpis.forEach((kpi) => {
    const card = document.createElement('div');
    card.className = `kpi-card${kpi.variant ? ` kpi-card--${kpi.variant}` : ''}`;

    const deltaHtml = kpi.delta !== undefined
      ? `<div class="kpi-card__delta ${kpi.delta >= 0 ? 'kpi-card__delta--up' : 'kpi-card__delta--down'}">
           ${kpi.delta >= 0 ? '▲' : '▼'} ${Math.abs(kpi.delta)}%
         </div>`
      : '';

    card.innerHTML = `
      <div class="kpi-card__label">${kpi.label}</div>
      <div>
        <span class="kpi-card__value">${kpi.value}</span>
        ${kpi.unit ? `<span class="kpi-card__unit">${kpi.unit}</span>` : ''}
      </div>
      ${deltaHtml}
    `;

    row.appendChild(card);
  });

  return row;
}

/**
 * Build a single module summary panel (e.g. Hydrostatics, Stability).
 * @param {{title: string, index: string, rows: Array<{label: string, value: string}>}} module
 * @returns {HTMLElement}
 */
function buildModulePanel(module) {
  const panel = document.createElement('div');
  panel.className = 'panel panel--ticked module-panel';

  const rowsHtml = module.rows
    .map((row) => `<div class="module-panel__row"><dt>${row.label}</dt><dd>${row.value}</dd></div>`)
    .join('');

  panel.innerHTML = `
    <div class="module-panel__header">
      <span class="module-panel__title">${module.title}</span>
      <span class="module-panel__index">${module.index}</span>
    </div>
    <dl class="module-panel__body">${rowsHtml}</dl>
  `;

  return panel;
}

/**
 * Build the active design selector strip.
 * @param {Array<{id: string, name: string}>} designs
 * @param {string} activeId
 * @param {(id: string) => void} onChange
 * @returns {HTMLElement}
 */
function buildActiveDesignStrip(designs, activeId, onChange) {
  const strip = document.createElement('div');
  strip.className = 'active-design-strip';

  const optionsHtml = designs
    .map((d) => `<option value="${d.id}" ${d.id === activeId ? 'selected' : ''}>${d.name}</option>`)
    .join('');

  strip.innerHTML = `
    <span class="active-design-strip__label">Active Design</span>
    <select aria-label="Select active design">${optionsHtml}</select>
  `;

  strip.querySelector('select').addEventListener('change', (e) => onChange(e.target.value));

  return strip;
}

/**
 * Build the empty-state panel shown when no design exists yet.
 * @returns {HTMLElement}
 */
function buildEmptyState() {
  const empty = document.createElement('div');
  empty.className = 'dashboard-empty';
  empty.innerHTML = `
    <div class="dashboard-empty__title">No design yet</div>
    <p class="dashboard-empty__text">Create a vessel design to see hydrostatics, stability, resistance, and weight results here.</p>
    <a href="analysis.html" class="btn btn-primary">Create Design</a>
  `;
  return empty;
}