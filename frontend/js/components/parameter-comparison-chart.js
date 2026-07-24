/**
 * Parameter Comparison Chart Component
 * Renders a grouped bar chart comparing one parameter
 * (e.g. displacement, brake power) across multiple designs.
 */

import { prepareCanvas, readChartColors } from './hydrostatic-chart.js';

/**
 * Render the parameter comparison bar chart.
 * @param {HTMLCanvasElement} canvas
 * @param {Array<{designName: string, value: number}>} data
 * @param {{label: string, unit: string}} parameter
 */
export function renderParameterComparisonChart(canvas, data, parameter) {
  const ctx = prepareCanvas(canvas);
  const { width, height } = canvas.getBoundingClientRect();
  const colors = readChartColors();

  const padding = { top: 30, right: 20, bottom: 50, left: 20 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;

  const maxValue = Math.max(...data.map((d) => d.value), 1);
  const barSlot = plotWidth / data.length;
  const barWidth = barSlot * 0.5;

  ctx.clearRect(0, 0, width, height);

  ctx.font = '12px "IBM Plex Serif", serif';
  ctx.fillStyle = colors.ink;
  ctx.textAlign = 'left';
  ctx.fillText(`${parameter.label} (${parameter.unit})`, padding.left, 16);

  data.forEach((item, i) => {
    const x = padding.left + i * barSlot + (barSlot - barWidth) / 2;
    const barHeight = (item.value / maxValue) * plotHeight;
    const y = padding.top + plotHeight - barHeight;
    const isMax = item.value === maxValue;

    ctx.fillStyle = isMax ? colors.series3 : colors.series1;
    ctx.fillRect(x, y, barWidth, barHeight);

    ctx.fillStyle = colors.ink;
    ctx.font = '11px "IBM Plex Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillText(formatValue(item.value), x + barWidth / 2, y - 8);

    ctx.fillStyle = colors.axis;
    ctx.fillText(item.designName, x + barWidth / 2, padding.top + plotHeight + 18);
  });
}

/** @param {number} value */
function formatValue(value) {
  return Number.isInteger(value) ? value.toString() : value.toFixed(2);
}