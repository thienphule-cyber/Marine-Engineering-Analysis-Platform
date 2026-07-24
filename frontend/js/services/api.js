/**
 * API Service — Core HTTP Client
 * Centralizes all communication with the Python backend.
 * Other service files (vessel-service.js, report-service.js) build
 * on top of this instead of calling fetch() directly.
 */

const DEFAULT_BASE_URL = 'http://127.0.0.1:8001';
const API_PREFIX = '/api/v1';

let baseUrl = DEFAULT_BASE_URL;

/**
 * Override the backend base URL (e.g. for a different environment).
 * @param {string} url
 */
export function setBaseUrl(url) {
  baseUrl = url.replace(/\/$/, '');
}

/**
 * Get the current backend base URL, used to resolve relative
 * download URLs (e.g. from report-service.js) into absolute ones —
 * a relative /reports/files/... path would otherwise resolve
 * against the frontend's own origin instead of the backend's.
 * @returns {string}
 */
export function getBaseUrl() {
  return baseUrl;
}

/**
 * Custom error class carrying HTTP status and parsed backend error body.
 */
export class ApiError extends Error {
  /**
   * @param {string} message
   * @param {number} status
   * @param {object|null} body
   */
  constructor(message, status, body = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.body = body;
  }
}

/**
 * Build the full request URL from an API path.
 * @param {string} path - e.g. '/hydrostatics/calculate'
 * @returns {string}
 */
function buildUrl(path) {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  return `${baseUrl}${API_PREFIX}${cleanPath}`;
}

/**
 * Core request handler. Wraps fetch with JSON handling,
 * error normalization, and optional query params.
 * @param {string} path
 * @param {object} [options]
 * @param {string} [options.method]
 * @param {object} [options.body]
 * @param {Record<string, string|number|boolean>} [options.params]
 * @param {AbortSignal} [options.signal]
 * @returns {Promise<any>}
 */
export async function request(path, options = {}) {
  const { method = 'GET', body, params, signal } = options;

  const url = new URL(buildUrl(path));
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        url.searchParams.set(key, String(value));
      }
    });
  }

  const fetchOptions = {
    method,
    headers: { 'Content-Type': 'application/json' },
    signal,
  };

  if (body !== undefined) {
    fetchOptions.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(url.toString(), fetchOptions);
  } catch (networkError) {
    throw new ApiError(
      'Unable to reach the backend server. Check that it is running and reachable.',
      0,
      null
    );
  }

  const contentType = response.headers.get('content-type') || '';
  const isJson = contentType.includes('application/json');
  const data = isJson ? await response.json().catch(() => null) : await response.text();

  if (!response.ok) {
    const message =
      (isJson && data && (data.detail || data.message)) ||
      `Request failed with status ${response.status}`;
    throw new ApiError(message, response.status, isJson ? data : null);
  }

  return data;
}

/** Convenience wrappers */
export const apiGet = (path, params, signal) => request(path, { method: 'GET', params, signal });
export const apiPost = (path, body, signal) => request(path, { method: 'POST', body, signal });
export const apiPut = (path, body, signal) => request(path, { method: 'PUT', body, signal });
export const apiDelete = (path, signal) => request(path, { method: 'DELETE', signal });