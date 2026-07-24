/**
 * GZ Curve Chart Component
 * Renders the righting arm (GZ) curve against heel angle,
 * with a zero-line reference and the maximum GZ point marked.
 */

import { prepareCanvas, readChartColors } from './hydrostatic-chart.js';

/**
 * Render the GZ curve.
 * @param {HTMLCanvasElement} canvas
 * @param {Array<{angle: number, gz: number}>} points - angle in degrees, gz in meters
 */
export function renderGZCurveChart(canvas, points) {
  const ctx = prepareCanvas(canvas);
  const { width, height } = canvas.getBoundingClientRect();
  const colors = readChartColors();

  const padding = { top: 20, right: 20, bottom: 40, left: 50 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;

  const maxAngle = Math.max(...points.map((p) => p.angle));
  const maxGZ = Math.max(...points.map((p) => p.gz), 0.01);
  const minGZ = Math.min(...points.map((p) => p.gz), 0);

  const xScale = (angle) => padding.left + (angle / maxAngle) * plotWidth;
  const yScale = (gz) => padding.top + plotHeight - ((gz - minGZ) / (maxGZ - minGZ)) * plotHeight;

  ctx.clearRect(0, 0, width, height);

  // Gridlines + axes
  ctx.strokeStyle = colors.grid;
  ctx.lineWidth = 1;
  ctx.font = '11px "IBM Plex Mono", monospace';
  ctx.fillStyle = colors.axis;

  const angleStep = 30;
  for (let a = 0; a <= maxAngle; a += angleStep) {
    const x = xScale(a);
    ctx.beginPath();
    ctx.moveTo(x, padding.top);
    ctx.lineTo(x, padding.top + plotHeight);
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.fillText(`${a}°`, x, height - padding.bottom + 16);
  }

  // Zero line (GZ = 0)
  const zeroY = yScale(0);
  ctx.strokeStyle = colors.axis;
  ctx.beginPath();
  ctx.moveTo(padding.left, zeroY);
  ctx.lineTo(width - padding.right, zeroY);
  ctx.stroke();

  // GZ curve line
  ctx.strokeStyle = colors.series1;
  ctx.lineWidth = 2;
  ctx.beginPath();
  points.forEach((p, i) => {
    const x = xScale(p.angle);
    const y = yScale(p.gz);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  // Max GZ marker
  const maxPoint = points.reduce((a, b) => (b.gz > a.gz ? b : a), points[0]);
  const maxX = xScale(maxPoint.angle);
  const maxY = yScale(maxPoint.gz);
  ctx.fillStyle = colors.series3;
  ctx.beginPath();
  ctx.arc(maxX, maxY, 4, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = colors.ink;
  ctx.textAlign = 'left';
  ctx.fillText(`GZmax ${maxPoint.gz.toFixed(2)} m @ ${maxPoint.angle}°`, maxX + 8, maxY - 8);
}