/**
 * Report Service
 * Wraps report generation endpoints (Module 4): technical reports,
 * engineering summaries, design sheets, and comparison reports. Report
 * files are returned by the backend as downloadable documents at a
 * relative path (e.g. /reports/files/xxx.pdf), which must be resolved
 * against the backend's own origin — not the frontend's — before use.
 */

import { apiGet, apiPost, ApiError, getBaseUrl } from './api.js';

/**
 * Request generation of a technical report for a saved design.
 * @param {string} designId
 * @param {{format?: 'pdf'|'docx'}} [options]
 * @returns {Promise<{reportId: string, downloadUrl: string}>}
 */
export function generateTechnicalReport(designId, options = {}) {
  return apiPost('/reports/technical', { designId, format: options.format || 'pdf' });
}

/**
 * Request generation of a concise engineering summary for a saved design.
 * @param {string} designId
 * @param {{format?: 'pdf'|'docx'}} [options]
 * @returns {Promise<{reportId: string, downloadUrl: string}>}
 */
export function generateEngineeringSummary(designId, options = {}) {
  return apiPost('/reports/summary', { designId, format: options.format || 'pdf' });
}

/**
 * Request generation of a design sheet (single-page spec sheet) for a saved design.
 * @param {string} designId
 * @param {{format?: 'pdf'|'docx'}} [options]
 * @returns {Promise<{reportId: string, downloadUrl: string}>}
 */
export function generateDesignSheet(designId, options = {}) {
  return apiPost('/reports/design-sheet', { designId, format: options.format || 'pdf' });
}

/**
 * Request generation of a comparison report covering multiple designs.
 * @param {Array<string>} designIds
 * @param {string} baselineId
 * @returns {Promise<{reportId: string, downloadUrl: string}>}
 */
export function generateComparisonReport(designIds, baselineId) {
  return apiPost('/reports/comparison', { designIds, baselineId });
}

/**
 * Fetch the status of a report generation job (useful if report
 * generation is handled asynchronously on the backend).
 * @param {string} reportId
 * @returns {Promise<{status: 'pending'|'ready'|'failed', downloadUrl?: string}>}
 */
export function getReportStatus(reportId) {
  return apiGet(`/reports/${reportId}/status`);
}

/**
 * Trigger a browser download for a generated report file.
 *
 * The backend returns a relative path (e.g. /reports/files/xxx.pdf).
 * Resolving it as-is against the current page's origin would 404,
 * since the frontend's static server has no /reports/files/ route —
 * the file only exists on the backend. This prefixes the URL with
 * the backend's base URL unless it is already absolute.
 * @param {string} downloadUrl - absolute or relative URL returned by the backend
 * @param {string} [filename] - suggested filename for the download
 */
export function downloadReport(downloadUrl, filename) {
  const isAbsolute = /^https?:\/\//i.test(downloadUrl);
  const fullUrl = isAbsolute ? downloadUrl : `${getBaseUrl()}${downloadUrl}`;

  const link = document.createElement('a');
  link.href = fullUrl;
  if (filename) link.download = filename;
  link.rel = 'noopener';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

/**
 * Fetch previously generated reports list for a design (report history).
 * @param {string} designId
 * @returns {Promise<Array<{reportId: string, type: string, createdAt: string, downloadUrl: string}>>}
 */
export function listReportsForDesign(designId) {
  return apiGet(`/design/${designId}/reports`);
}

export { ApiError };