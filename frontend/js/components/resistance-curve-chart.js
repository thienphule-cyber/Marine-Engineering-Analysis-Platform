/**
 * Resistance & Power Curve Chart Component
 * Renders resistance (or power) against speed as a line chart.
 * Supports two overlaid series (e.g. resistance and brake power)
 * on independently normalized scales.
 */

import { prepareCanvas, readChartColors } from './hydrostatic-chart.js';

/**
 * Render the resistance/power vs speed chart.
 * @param {HTMLCanvasElement} canvas
 * @param {Array<{speed: number, resistance: number, power: number}>} series
 */
export function renderResistanceCurveChart(canvas, series) {
  const ctx = prepareCanvas(canvas);
  const { width, height } = canvas.getBoundingClientRect();
  const colors = readChartColors();

  const padding = { top: 20, right: 20, bottom: 40, left: 55 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;

  const maxSpeed = Math.max(...series.map((p) => p.speed));
  const maxResistance = Math.max(...series.map((p) => p.resistance), 1);
  const maxPower = Math.max(...series.map((p) => p.power), 1);

  const xScale = (speed) => padding.left + (speed / maxSpeed) * plotWidth;
  const yScaleResistance = (r) => padding.top + plotHeight - (r / maxResistance) * plotHeight;
  const yScalePower = (p) => padding.top + plotHeight - (p / maxPower) * plotHeight;

  ctx.clearRect(0, 0, width, height);

  drawGrid(ctx, padding, plotWidth, plotHeight, colors);

  drawSeries(ctx, series, xScale, yScaleResistance, 'speed', 'resistance', colors.series1);
  drawSeries(ctx, series, xScale, yScalePower, 'speed', 'power', colors.series2);

  // X axis labels (speed)
  ctx.fillStyle = colors.axis;
  ctx.font = '11px "IBM Plex Mono", monospace';
  ctx.textAlign = 'center';
  const speedStep = Math.ceil(maxSpeed / 6);
  for (let s = 0; s <= maxSpeed; s += speedStep) {
    ctx.fillText(`${s} kn`, xScale(s), height - padding.bottom + 16);
  }
}

function drawGrid(ctx, padding, plotWidth, plotHeight, colors) {
  ctx.strokeStyle = colors.grid;
  ctx.lineWidth = 1;
  const rows = 4;
  for (let i = 0; i <= rows; i++) {
    const y = padding.top + (plotHeight / rows) * i;
    ctx.beginPath();
    ctx.moveTo(padding.left, y);
    ctx.lineTo(padding.left + plotWidth, y);
    ctx.stroke();
  }
}

function drawSeries(ctx, series, xScale, yScale, xKey, yKey, color) {
  ctx.strokeStyle = color;
  ctx.lineWidth = 2;
  ctx.beginPath();
  series.forEach((point, i) => {
    const x = xScale(point[xKey]);
    const y = yScale(point[yKey]);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  // Point markers
  ctx.fillStyle = color;
  series.forEach((point) => {
    const x = xScale(point[xKey]);
    const y = yScale(point[yKey]);
    ctx.beginPath();
    ctx.arc(x, y, 2.5, 0, Math.PI * 2);
    ctx.fill();
  });
}