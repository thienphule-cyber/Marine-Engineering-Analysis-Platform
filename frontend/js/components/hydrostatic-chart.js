/**
 * Hydrostatic Chart Component
 * Renders a horizontal bar chart of key hydrostatic results
 * (Displacement, KB, BMt, LCB, LCF) on a canvas element.
 */

/**
 * Render the hydrostatic bar chart.
 * @param {HTMLCanvasElement} canvas
 * @param {Array<{label: string, value: number, unit: string}>} data
 */
export function renderHydrostaticChart(canvas, data) {
  const ctx = prepareCanvas(canvas);
  const { width, height } = canvas.getBoundingClientRect();
  const colors = readChartColors();

  const paddingLeft = 140;
  const paddingRight = 60;
  const barHeight = 22;
  const gap = 16;
  const maxValue = Math.max(...data.map((d) => d.value), 1);

  ctx.clearRect(0, 0, width, height);
  ctx.font = '12px "IBM Plex Mono", monospace';

  data.forEach((item, i) => {
    const y = i * (barHeight + gap) + gap;
    const barMaxWidth = width - paddingLeft - paddingRight;
    const barWidth = (item.value / maxValue) * barMaxWidth;

    // Label
    ctx.fillStyle = colors.axis;
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillText(item.label, paddingLeft - 12, y + barHeight / 2);

    // Bar track
    ctx.fillStyle = colors.grid;
    ctx.fillRect(paddingLeft, y, barMaxWidth, barHeight);

    // Bar value
    ctx.fillStyle = colors.series1;
    ctx.fillRect(paddingLeft, y, barWidth, barHeight);

    // Value label
    ctx.fillStyle = colors.ink;
    ctx.textAlign = 'left';
    ctx.fillText(`${formatNumber(item.value)} ${item.unit}`, paddingLeft + barWidth + 10, y + barHeight / 2);
  });
}

/** @param {number} n */
function formatNumber(n) {
  return Number.isInteger(n) ? n.toString() : n.toFixed(2);
}

/**
 * Set canvas resolution for crisp rendering on high-DPI screens.
 * @param {HTMLCanvasElement} canvas
 * @returns {CanvasRenderingContext2D}
 */
export function prepareCanvas(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  return ctx;
}

/**
 * Read chart color tokens from CSS custom properties defined in main.css/charts.css.
 * @returns {{grid: string, axis: string, ink: string, series1: string, series2: string, series3: string, alert: string}}
 */
export function readChartColors() {
  const styles = getComputedStyle(document.documentElement);
  return {
    grid: styles.getPropertyValue('--chart-grid-color').trim(),
    axis: styles.getPropertyValue('--chart-axis-color').trim(),
    ink: styles.getPropertyValue('--color-ink').trim(),
    series1: styles.getPropertyValue('--chart-series-1').trim(),
    series2: styles.getPropertyValue('--chart-series-2').trim(),
    series3: styles.getPropertyValue('--chart-series-3').trim(),
    alert: styles.getPropertyValue('--chart-series-alert').trim(),
  };
}