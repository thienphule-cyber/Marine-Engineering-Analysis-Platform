/**
 * Application Entry Point
 * Detects the current page and wires together components, services,
 * and utils accordingly. Each HTML page is expected to set
 * `document.body.dataset.page` to one of:
 * "dashboard" | "analysis" | "comparison" | "report" | "case-study"
 *
 * Example: <body data-page="dashboard">
 *
 * STRUCTURAL RULE: within each page initializer, core interactivity
 * (event listeners the user directly triggers — form submit, button
 * clicks) is registered BEFORE any auxiliary data-loading API call
 * that isn't required for that listener to exist. Auxiliary loads
 * (presets, history, secondary lists) are wrapped in isolate() so a
 * failure there is logged and shown inline, without preventing the
 * page's core interactions from working. This avoids a class of bug
 * where an unrelated failed API call silently breaks button clicks
 * elsewhere on the same page.
 */

import { renderPresetSelector } from './components/preset-selector.js';
import {
  renderVesselInputForm,
  populateForm,
} from './components/vessel-input-form.js';
import { initDashboard } from './components/dashboard.js';
import { renderHydrostaticChart } from './components/hydrostatic-chart.js';
import { renderGZCurveChart } from './components/gz-curve-chart.js';
import { renderResistanceCurveChart } from './components/resistance-curve-chart.js';
import { renderParameterComparisonChart } from './components/parameter-comparison-chart.js';
import { renderComparisonTable } from './components/design-comparison-table.js';

import {
  runFullAnalysis,
  getPresets,
  getCaseStudies,
  getCaseStudyById,
  listDesigns,
  saveDesign,
  compareDesigns,
} from './services/vessel-service.js';
import {
  generateTechnicalReport,
  generateEngineeringSummary,
  generateDesignSheet,
  downloadReport,
  listReportsForDesign,
} from './services/report-service.js';
import { ApiError, getBaseUrl } from './services/api.js';

import { validateVesselInput } from './utils/validators.js';
import { formatDate } from './utils/formatters.js';

/* ==========================================================
   Bootstrap
   ========================================================== */

document.addEventListener('DOMContentLoaded', () => {
  const page = document.body.dataset.page;

  const initializers = {
    dashboard: initDashboardPage,
    analysis: initAnalysisPage,
    comparison: initComparisonPage,
    report: initReportPage,
    'case-study': initCaseStudyPage,
  };

  const init = initializers[page];
  if (!init) {
    console.warn(`No page initializer found for data-page="${page}"`);
    return;
  }

  init().catch((error) => reportFatalError(error));
});

/* ==========================================================
   Shared helper: isolate auxiliary data loads
   ========================================================== */

/**
 * Run an async data-loading step in isolation: failures here are
 * logged and reported inline (via a fallback UI callback) instead of
 * propagating up and preventing subsequent code — such as event
 * listener registration — from running. Use this for any auxiliary
 * data load (presets, history, secondary lists) that a page's core
 * interactivity should not depend on.
 * @param {() => Promise<void>} task
 * @param {(error: Error) => void} [onError]
 */
async function isolate(task, onError) {
  try {
    await task();
  } catch (error) {
    console.error('Isolated task failed:', error);
    if (onError) onError(error);
  }
}

/* ==========================================================
   Dashboard page (index.html)
   ========================================================== */

async function initDashboardPage() {
  const gridEl = document.querySelector('.dashboard-grid');
  if (!gridEl) return;

  showLoading(gridEl);

  // Dashboard has no interactivity independent of the design list
  // itself, so a failure here is treated as page-fatal (handled by
  // the caller's reportFatalError), unlike the isolate() pattern
  // used on pages with a core action that should survive a failed
  // auxiliary load.
  const designs = await listDesigns();

  if (!designs || designs.length === 0) {
    initDashboard(gridEl, { designs: [] });
    return;
  }

  const activeDesignId = designs[0].id;
  const activeDesign = designs.find((d) => d.id === activeDesignId);

  const state = {
    designs,
    activeDesignId,
    kpis: buildKpisFromDesign(activeDesign),
    modules: buildModuleSummaries(activeDesign),
  };

  initDashboard(gridEl, state);

  gridEl.addEventListener('dashboard:design-changed', async (event) => {
    const newDesign = designs.find((d) => d.id === event.detail.designId);
    initDashboard(gridEl, {
      designs,
      activeDesignId: event.detail.designId,
      kpis: buildKpisFromDesign(newDesign),
      modules: buildModuleSummaries(newDesign),
    });
  });
}

/**
 * Build the KPI summary row data from a design's results.
 * @param {object} design
 * @returns {Array<object>}
 */
function buildKpisFromDesign(design) {
  const r = design?.results || {};
  return [
    { label: 'Displacement', value: r.hydrostatics?.displacement ?? '—', unit: 'kg' },
    { label: 'GM', value: r.stability?.gm ?? '—', unit: 'm' },
    { label: 'Brake Power', value: r.resistancePower?.brakePower ?? '—', unit: 'kW' },
    { label: 'Lightship Weight', value: r.weightEstimation?.lightshipWeight ?? '—', unit: 'kg' },
  ];
}

/**
 * Build module summary panel data from a design's results.
 * @param {object} design
 * @returns {Array<object>}
 */
function buildModuleSummaries(design) {
  const r = design?.results || {};
  return [
    {
      title: 'Hydrostatics',
      index: 'M1.A',
      rows: [
        { label: 'Displacement', value: `${r.hydrostatics?.displacement ?? '—'} kg` },
        { label: 'LCB', value: `${r.hydrostatics?.lcb ?? '—'} %LWL` },
        { label: 'KB', value: `${r.hydrostatics?.kb ?? '—'} m` },
      ],
    },
    {
      title: 'Stability',
      index: 'M1.B',
      rows: [
        { label: 'GM', value: `${r.stability?.gm ?? '—'} m` },
        { label: 'GZmax', value: `${r.stability?.gzMax ?? '—'} m` },
      ],
    },
    {
      title: 'Resistance & Power',
      index: 'M1.C',
      rows: [
        { label: 'Resistance', value: `${r.resistancePower?.resistance ?? '—'} N` },
        { label: 'Brake Power', value: `${r.resistancePower?.brakePower ?? '—'} kW` },
      ],
    },
    {
      title: 'Weight Estimation',
      index: 'M1.D',
      rows: [
        { label: 'Lightship Weight', value: `${r.weightEstimation?.lightshipWeight ?? '—'} kg` },
        { label: 'Margin', value: `${r.weightEstimation?.margin ?? '—'} kg` },
      ],
    },
  ];
}

/* ==========================================================
   Analysis page (analysis.html)
   ========================================================== */

async function initAnalysisPage() {
  const formEl = document.querySelector('.vessel-form');
  const presetContainer = document.querySelector('.preset-selector');
  if (!formEl) return;

  renderVesselInputForm(formEl);

  // Core interactivity: registered immediately, independent of any
  // network call below. This is what makes "Run Analysis" work even
  // if preset loading fails.
  formEl.addEventListener('vessel-form:submit', async (event) => {
    const vesselInput = event.detail;

    const validation = validateVesselInput(vesselInput);
    if (!validation.valid) {
      applyFieldErrors(formEl, validation.errors);
      return;
    }

    const submitBtn = formEl.querySelector('[data-action="submit"]');
    setButtonLoading(submitBtn, true);

    try {
      const results = await runFullAnalysis(vesselInput);
      renderAnalysisResults(results);
      await promptSaveDesign(vesselInput, results);
    } catch (error) {
      showApiError(formEl, error);
    } finally {
      setButtonLoading(submitBtn, false);
    }
  });

  // Auxiliary data load: isolated, so a failure here never blocks the
  // submit listener above.
  if (presetContainer) {
    await isolate(
      async () => {
        const presets = await getPresets();
        renderPresetSelector(presetContainer, presets);

        presetContainer.addEventListener('preset:selected', (event) => {
          populateForm(formEl, event.detail.preset.defaults || {});
        });
      },
      () => {
        presetContainer.innerHTML =
          '<p class="text-muted text-signal">Could not load presets. You can still enter values manually.</p>';
      }
    );
  }
}

/**
 * Render all analysis result charts on the analysis page.
 * @param {object} results - combined output from runFullAnalysis
 */
function renderAnalysisResults(results) {
  const resultsSection = document.querySelector('.analysis-results');
  if (resultsSection) resultsSection.hidden = false;

  const hydrostaticCanvas = document.querySelector('#hydrostatic-chart');
  if (hydrostaticCanvas && results.hydrostatics) {
    renderHydrostaticChart(hydrostaticCanvas, [
      { label: 'Displacement', value: results.hydrostatics.displacement, unit: 'kg' },
      { label: 'KB', value: results.hydrostatics.kb, unit: 'm' },
      { label: 'BMt', value: results.hydrostatics.bmt, unit: 'm' },
    ]);
  }

  const gzCanvas = document.querySelector('#gz-curve-chart');
  if (gzCanvas && results.stability?.gzCurve) {
    renderGZCurveChart(gzCanvas, results.stability.gzCurve);
  }

  const resistanceCanvas = document.querySelector('#resistance-curve-chart');
  if (resistanceCanvas && results.resistancePower?.curve) {
    renderResistanceCurveChart(resistanceCanvas, results.resistancePower.curve);
  }

  resultsSection?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Offer to save the design after a successful analysis run.
 * @param {object} vesselInput
 * @param {object} results
 */
async function promptSaveDesign(vesselInput, results) {
  const saveBtn = document.querySelector('[data-action="save-design"]');
  if (!saveBtn) return;

  saveBtn.hidden = false;
  saveBtn.disabled = false;
  saveBtn.textContent = 'Save Design';

  saveBtn.onclick = async () => {
    const name = prompt('Name this design:', vesselInput.vesselType || 'Untitled Design');
    if (!name) return;

    setButtonLoading(saveBtn, true);
    try {
      await saveDesign({ name, input: vesselInput, results });
      saveBtn.textContent = 'Saved';
      saveBtn.disabled = true;
    } catch (error) {
      alert(`Could not save design: ${error.message}`);
    } finally {
      setButtonLoading(saveBtn, false);
      if (saveBtn.disabled) saveBtn.textContent = 'Saved';
    }
  };
}

/* ==========================================================
   Comparison page (comparison.html)
   ========================================================== */

async function initComparisonPage() {
  const tableWrap = document.querySelector('.comparison-wrap');
  const chartCanvas = document.querySelector('#parameter-comparison-chart');
  const toolbar = document.querySelector('.comparison-toolbar');
  if (!tableWrap) return;

  // Comparison page has no interactivity independent of the design
  // list itself, so a failure here is page-fatal (handled by the
  // caller's reportFatalError) — same rationale as the dashboard page.
  const designs = await listDesigns();

  if (!designs || designs.length < 2) {
    tableWrap.innerHTML = `
      <div class="dashboard-empty">
        <div class="dashboard-empty__title">Not enough designs to compare</div>
        <p class="dashboard-empty__text">Save at least two designs from the Analysis page to compare them here.</p>
        <a href="analysis.html" class="btn btn-primary">Create Design</a>
      </div>
    `;
    return;
  }

  const baselineId = designs[0].id;
  const selectedIds = designs.map((d) => d.id);

  if (toolbar) {
    toolbar.querySelector('.comparison-toolbar__count').textContent =
      `${selectedIds.length} designs selected`;
  }

  const comparison = await compareDesigns(selectedIds, baselineId);
  renderComparisonTable(tableWrap, designs, comparison.rowGroups, baselineId);

  if (chartCanvas && comparison.rowGroups.length > 0) {
    const displacementRow = comparison.rowGroups
      .flatMap((g) => g.rows)
      .find((row) => row.label.toLowerCase().includes('displacement'));

    if (displacementRow) {
      const chartData = designs.map((d) => ({
        designName: d.name,
        value: displacementRow.values[d.id],
      }));
      renderParameterComparisonChart(chartCanvas, chartData, {
        label: displacementRow.label,
        unit: displacementRow.unit,
      });
    }
  }
}

/* ==========================================================
   Report page (report.html)
   ========================================================== */

async function initReportPage() {
  const container = document.querySelector('.report-page');
  if (!container) return;

  const selectEl = container.querySelector('#report-design-select');
  const historyEl = container.querySelector('.report-history');

  /**
   * Refresh the report history list for a given design. Isolated:
   * a failure here only affects the history list, never the
   * generate-report buttons below.
   * @param {string} designId
   */
  const refreshHistory = async (designId) => {
    if (!historyEl || !designId) return;
    await isolate(
      async () => {
        const reports = await listReportsForDesign(designId);
        historyEl.innerHTML = reports.length
          ? reports
              .map(
                (r) => `
          <li>
            <span class="text-mono">${r.type}</span>
            <span class="text-muted">${formatDate(r.createdAt)}</span>
            <a href="${getBaseUrl()}${r.downloadUrl}" data-download>Download</a>
          </li>`
              )
              .join('')
          : '<li class="text-muted">No reports generated yet.</li>';
      },
      () => {
        historyEl.innerHTML = '<li class="text-signal">Could not load report history.</li>';
      }
    );
  };

  // Core interactivity: report generation buttons are wired up
  // immediately, independent of whether the design list or history
  // below successfully loads.
  bindReportAction(container, '[data-action="generate-technical"]', selectEl, generateTechnicalReport, 'Technical Report');
  bindReportAction(container, '[data-action="generate-summary"]', selectEl, generateEngineeringSummary, 'Engineering Summary');
  bindReportAction(container, '[data-action="generate-design-sheet"]', selectEl, generateDesignSheet, 'Design Sheet');

  // Auxiliary data load: isolated, so a failure here never blocks the
  // three bindReportAction() calls above.
  await isolate(
    async () => {
      const designs = await listDesigns();
      if (selectEl) {
        selectEl.innerHTML = designs.length
          ? designs.map((d) => `<option value="${d.id}">${d.name}</option>`).join('')
          : '<option value="">No saved designs</option>';
        selectEl.addEventListener('change', (e) => refreshHistory(e.target.value));
      }
      if (selectEl && designs.length > 0) {
        await refreshHistory(designs[0].id);
      }
    },
    () => {
      if (selectEl) selectEl.innerHTML = '<option value="">Could not load designs</option>';
    }
  );
}

/**
 * Wire a report-generation button to its API call and trigger a download.
 * @param {HTMLElement} container
 * @param {string} buttonSelector
 * @param {HTMLSelectElement} selectEl
 * @param {(designId: string) => Promise<{downloadUrl: string}>} generateFn
 * @param {string} label
 */
function bindReportAction(container, buttonSelector, selectEl, generateFn, label) {
  const btn = container.querySelector(buttonSelector);
  if (!btn) return;

  btn.addEventListener('click', async () => {
    const designId = selectEl?.value;
    if (!designId) {
      alert('Select a design first.');
      return;
    }

    setButtonLoading(btn, true);
    try {
      const result = await generateFn(designId);
      downloadReport(result.downloadUrl, `${label.replace(/\s+/g, '_')}.pdf`);
    } catch (error) {
      alert(`Could not generate ${label.toLowerCase()}: ${error.message}`);
    } finally {
      setButtonLoading(btn, false);
    }
  });
}

/* ==========================================================
   Case study page (case-study.html)
   ========================================================== */

async function initCaseStudyPage() {
  const listEl = document.querySelector('.case-study-list');
  const detailEl = document.querySelector('.case-study-detail');
  if (!listEl) return;

  // Core interactivity: click handling on the case study list is
  // registered immediately, independent of whether the list itself
  // has loaded yet (the listener simply has nothing to act on until
  // the auxiliary load below populates the buttons).
  listEl.addEventListener('click', async (event) => {
    const btn = event.target.closest('[data-case-id]');
    if (!btn) return;

    listEl.querySelectorAll('.preset-chip').forEach((chip) =>
      chip.setAttribute('aria-pressed', String(chip === btn))
    );

    if (!detailEl) return;
    showLoading(detailEl);
    await isolate(
      async () => {
        const caseStudy = await getCaseStudyById(btn.dataset.caseId);
        renderCaseStudyDetail(detailEl, caseStudy);
      },
      () => {
        detailEl.innerHTML = '<p class="text-signal">Could not load this case study.</p>';
      }
    );
  });

  // Auxiliary data load: isolated, so a failure here still leaves the
  // click listener above intact (it just has an empty list to click on).
  await isolate(
    async () => {
      const caseStudies = await getCaseStudies();
      listEl.innerHTML = caseStudies
        .map((cs) => `<button type="button" class="preset-chip" data-case-id="${cs.id}">${cs.name}</button>`)
        .join('');
      listEl.querySelector('[data-case-id]')?.click();
    },
    () => {
      listEl.innerHTML = '<p class="text-signal">Could not load case studies.</p>';
    }
  );
}

/**
 * Render the detail panel for a selected case study vessel.
 * @param {HTMLElement} container
 * @param {object} caseStudy
 */
function renderCaseStudyDetail(container, caseStudy) {
  container.innerHTML = `
    <h3>${caseStudy.name}</h3>
    <p class="text-muted">${caseStudy.description || ''}</p>
    <div class="chart-canvas-wrap">
      <canvas id="case-study-hydrostatic-chart"></canvas>
    </div>
  `;

  const canvas = container.querySelector('#case-study-hydrostatic-chart');
  if (canvas && caseStudy.results?.hydrostatics) {
    renderHydrostaticChart(canvas, [
      { label: 'Displacement', value: caseStudy.results.hydrostatics.displacement, unit: 'kg' },
      { label: 'KB', value: caseStudy.results.hydrostatics.kb, unit: 'm' },
      { label: 'BMt', value: caseStudy.results.hydrostatics.bmt, unit: 'm' },
    ]);
  }
}

/* ==========================================================
   Shared UI helpers
   ========================================================== */

/**
 * Show a waterline loading indicator inside a container while data loads.
 * @param {HTMLElement} container
 */
function showLoading(container) {
  container.innerHTML = '<div class="waterline waterline--loading" role="status" aria-label="Loading"></div>';
}

/**
 * Toggle a button's loading/disabled state.
 * @param {HTMLButtonElement} button
 * @param {boolean} isLoading
 */
function setButtonLoading(button, isLoading) {
  if (!button) return;
  button.disabled = isLoading;
  button.dataset.originalText = button.dataset.originalText || button.textContent;
  button.textContent = isLoading ? 'Working…' : button.dataset.originalText;
}

/**
 * Apply server- or client-side field errors to the vessel input form.
 * @param {HTMLElement} formEl
 * @param {Record<string, string>} errors
 */
function applyFieldErrors(formEl, errors) {
  formEl.querySelectorAll('.form-field').forEach((wrap) => wrap.classList.remove('has-error'));

  Object.entries(errors).forEach(([field, message]) => {
    const wrap = formEl.querySelector(`[data-field-id="${field}"]`);
    if (!wrap) return;
    wrap.classList.add('has-error');
    const errorEl = wrap.querySelector('.form-field__error');
    if (errorEl && message) errorEl.textContent = message;
  });

  formEl.querySelector('.has-error input, .has-error select')?.focus();
}

/**
 * Display a backend API error near the form, distinguishing
 * connectivity issues from validation/business errors.
 * @param {HTMLElement} formEl
 * @param {Error} error
 */
function showApiError(formEl, error) {
  const message =
    error instanceof ApiError
      ? error.message
      : 'Something went wrong while running the analysis. Please try again.';

  let banner = formEl.querySelector('.form-error-banner');
  if (!banner) {
    banner = document.createElement('div');
    banner.className = 'form-error-banner text-signal';
    formEl.prepend(banner);
  }
  banner.textContent = message;
}

/**
 * Fallback handler for unexpected errors during page initialization.
 * Used for pages where core content has no interactivity independent
 * of the primary data load (dashboard, comparison) — for pages with
 * an independent core action (analysis, report, case-study), that
 * action is wired up before any auxiliary load via isolate(), so this
 * fatal path should only be reached by a genuinely unrecoverable error.
 * @param {Error} error
 */
function reportFatalError(error) {
  console.error('Page initialization failed:', error);
  const main = document.querySelector('.site-main .container');
  if (main) {
    const banner = document.createElement('div');
    banner.className = 'dashboard-empty';
    banner.innerHTML = `
      <div class="dashboard-empty__title">Something went wrong</div>
      <p class="dashboard-empty__text">${error.message || 'Please refresh the page and try again.'}</p>
    `;
    main.prepend(banner);
  }
}