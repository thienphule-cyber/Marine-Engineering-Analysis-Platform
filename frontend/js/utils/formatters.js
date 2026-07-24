/**
 * Formatting Utilities
 * Consistent number, unit, and label formatting for display across
 * the dashboard, forms, charts, and comparison table — so a value
 * like displacement always reads the same way everywhere it appears.
 */

/**
 * Format a number with a fixed decimal precision, using locale-aware
 * thousands separators. Falls back to '—' for null/undefined/NaN.
 * @param {number|null|undefined} value
 * @param {number} [decimals=2]
 * @returns {string}
 */
export function formatNumber(value, decimals = 2) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  return Number(value).toLocaleString(undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

/**
 * Format a value with its unit label, e.g. formatWithUnit(12.4, 'm') -> "12.40 m".
 * @param {number|null|undefined} value
 * @param {string} unit
 * @param {number} [decimals=2]
 * @returns {string}
 */
export function formatWithUnit(value, unit, decimals = 2) {
  const formatted = formatNumber(value, decimals);
  if (formatted === '—') return formatted;
  return unit ? `${formatted} ${unit}` : formatted;
}

/**
 * Format a coefficient (Cb, Cp, Cm, Cwp) to 3 decimal places, the
 * conventional precision for naval architecture form coefficients.
 * @param {number|null|undefined} value
 * @returns {string}
 */
export function formatCoefficient(value) {
  return formatNumber(value, 3);
}

/**
 * Format a percentage deviation with an explicit sign, e.g. "+4.2%" / "-1.0%".
 * @param {number} value
 * @param {number} [decimals=1]
 * @returns {string}
 */
export function formatPercent(value, decimals = 1) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  const sign = value > 0 ? '+' : '';
  return `${sign}${value.toFixed(decimals)}%`;
}

/**
 * Format a mass value, auto-switching from kg to metric tons above
 * a threshold for readability (e.g. large displacement values).
 * @param {number} kg
 * @returns {string}
 */
export function formatMass(kg) {
  if (kg === null || kg === undefined || Number.isNaN(kg)) return '—';
  if (Math.abs(kg) >= 1000) {
    return `${formatNumber(kg / 1000, 2)} t`;
  }
  return `${formatNumber(kg, 0)} kg`;
}

/**
 * Format a speed value in knots.
 * @param {number} knots
 * @returns {string}
 */
export function formatSpeed(knots) {
  return formatWithUnit(knots, 'kn', 1);
}

/**
 * Format an angle in degrees.
 * @param {number} degrees
 * @returns {string}
 */
export function formatAngle(degrees) {
  const formatted = formatNumber(degrees, 1);
  if (formatted === '—') return formatted;
  return `${formatted}°`;
}

/**
 * Format an ISO date string into a short, readable date
 * (used for report history and saved-design timestamps).
 * @param {string} isoString
 * @returns {string}
 */
export function formatDate(isoString) {
  if (!isoString) return '—';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return '—';
  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

/**
 * Convert a snake_case or camelCase field key into a readable label,
 * e.g. "designSpeed" -> "Design Speed", "lcb_percent" -> "Lcb Percent".
 * Used as a fallback when no explicit label is defined for a field.
 * @param {string} key
 * @returns {string}
 */
export function formatFieldLabel(key) {
  const spaced = key
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/_/g, ' ');
  return spaced
    .split(' ')
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
}

/**
 * Truncate long design/report names for compact display contexts
 * (e.g. comparison table headers, chip labels).
 * @param {string} text
 * @param {number} [maxLength=24]
 * @returns {string}
 */
export function truncate(text, maxLength = 24) {
  if (!text) return '';
  return text.length > maxLength ? `${text.slice(0, maxLength - 1)}…` : text;
}