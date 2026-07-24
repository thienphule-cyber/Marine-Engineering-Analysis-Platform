/**
 * Design Comparison Table Component
 * Renders the side-by-side design comparison table (Module 3),
 * grouped by analysis category (Hydrostatics, Resistance & Power,
 * Weight Estimation), with the baseline design highlighted.
 */

/**
 * Render the comparison table.
 * @param {HTMLElement} container - wrapper element (e.g. .comparison-wrap)
 * @param {Array<{id: string, name: string}>} designs
 * @param {Array<{group: string, rows: Array<{label: string, unit: string, values: Record<string, number>}>}>} rowGroups
 * @param {string} baselineId
 */
export function renderComparisonTable(container, designs, rowGroups, baselineId) {
  container.innerHTML = '';

  const table = document.createElement('table');
  table.className = 'comparison-table';

  const caption = document.createElement('caption');
  caption.textContent = 'Design Comparison — Preliminary Analysis Results';
  table.appendChild(caption);

  table.appendChild(buildHead(designs, baselineId));
  table.appendChild(buildBody(designs, rowGroups, baselineId));

  container.appendChild(table);
}

function buildHead(designs, baselineId) {
  const thead = document.createElement('thead');
  const tr = document.createElement('tr');

  const cornerTh = document.createElement('th');
  cornerTh.scope = 'col';
  cornerTh.textContent = 'Parameter';
  tr.appendChild(cornerTh);

  designs.forEach((design) => {
    const th = document.createElement('th');
    th.scope = 'col';
    th.textContent = design.name;
    if (design.id === baselineId) th.classList.add('is-baseline');
    tr.appendChild(th);
  });

  thead.appendChild(tr);
  return thead;
}

function buildBody(designs, rowGroups, baselineId) {
  const tbody = document.createElement('tbody');

  rowGroups.forEach((group) => {
    const groupRow = document.createElement('tr');
    groupRow.className = 'group-label';
    const groupTh = document.createElement('th');
    groupTh.colSpan = designs.length + 1;
    groupTh.textContent = group.group;
    groupRow.appendChild(groupTh);
    tbody.appendChild(groupRow);

    group.rows.forEach((row) => {
      const tr = document.createElement('tr');

      const th = document.createElement('th');
      th.scope = 'row';
      th.textContent = row.unit ? `${row.label} [${row.unit}]` : row.label;
      tr.appendChild(th);

      const baselineValue = row.values[baselineId];

      designs.forEach((design) => {
        const td = document.createElement('td');
        const value = row.values[design.id];
        td.textContent = formatCell(value);

        if (design.id === baselineId) {
          td.classList.add('is-baseline');
        } else if (baselineValue !== undefined && value !== undefined) {
          td.appendChild(buildDelta(value, baselineValue));
        }

        tr.appendChild(td);
      });

      tbody.appendChild(tr);
    });
  });

  return tbody;
}

function buildDelta(value, baselineValue) {
  const span = document.createElement('span');
  const diffPct = baselineValue === 0 ? 0 : ((value - baselineValue) / baselineValue) * 100;
  const rounded = diffPct.toFixed(1);
  span.className = `delta ${diffPct <= 0 ? 'delta--favorable' : 'delta--unfavorable'}`;
  span.textContent = `${diffPct > 0 ? '+' : ''}${rounded}%`;
  return span;
}

function formatCell(value) {
  if (value === undefined || value === null) return '—';
  return Number.isInteger(value) ? value.toString() : value.toFixed(2);
}