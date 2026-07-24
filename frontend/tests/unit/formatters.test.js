import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

import {
  formatNumber,
  formatWithUnit,
  formatCoefficient,
  formatPercent,
  formatMass,
  formatSpeed,
  formatAngle,
  formatDate,
  formatFieldLabel,
  truncate,
} from '../../js/utils/formatters.js';

describe('formatNumber', () => {
  it('formats a number with default 2 decimals', () => {
    assert.equal(formatNumber(12.3456), '12.35');
  });

  it('formats with a custom decimal count', () => {
    assert.equal(formatNumber(12.3456, 1), '12.3');
  });

  it('returns em dash for null/undefined/NaN', () => {
    assert.equal(formatNumber(null), '—');
    assert.equal(formatNumber(undefined), '—');
    assert.equal(formatNumber(NaN), '—');
  });
});

describe('formatWithUnit', () => {
  it('appends the unit when value is valid', () => {
    assert.equal(formatWithUnit(12.4, 'm'), '12.40 m');
  });

  it('propagates the em dash without appending a unit', () => {
    assert.equal(formatWithUnit(null, 'm'), '—');
  });

  it('omits the unit suffix when unit is empty', () => {
    assert.equal(formatWithUnit(5, ''), '5.00');
  });
});

describe('formatCoefficient', () => {
  it('formats to 3 decimal places', () => {
    assert.equal(formatCoefficient(0.5123456), '0.512');
  });
});

describe('formatPercent', () => {
  it('adds a plus sign for positive values', () => {
    assert.equal(formatPercent(4.2), '+4.2%');
  });

  it('keeps the minus sign for negative values', () => {
    assert.equal(formatPercent(-1.0), '-1.0%');
  });

  it('returns em dash for invalid input', () => {
    assert.equal(formatPercent(NaN), '—');
  });
});

describe('formatMass', () => {
  it('formats sub-1000 kg values in kg', () => {
    assert.equal(formatMass(850), '850 kg');
  });

  it('switches to metric tons at or above 1000 kg', () => {
    assert.equal(formatMass(2500), '2.50 t');
  });

  it('returns em dash for invalid input', () => {
    assert.equal(formatMass(undefined), '—');
  });
});

describe('formatSpeed / formatAngle', () => {
  it('formats speed with knots unit', () => {
    assert.equal(formatSpeed(12), '12.0 kn');
  });

  it('formats angle with degree symbol', () => {
    assert.equal(formatAngle(30), '30.0°');
  });
});

describe('formatDate', () => {
  it('returns em dash for empty input', () => {
    assert.equal(formatDate(''), '—');
  });

  it('returns em dash for an invalid date string', () => {
    assert.equal(formatDate('not-a-date'), '—');
  });

  it('formats a valid ISO date string', () => {
    const result = formatDate('2026-07-22T00:00:00Z');
    assert.match(result, /2026/);
  });
});

describe('formatFieldLabel', () => {
  it('converts camelCase to a spaced, capitalized label', () => {
    assert.equal(formatFieldLabel('designSpeed'), 'Design Speed');
  });

  it('converts snake_case to a spaced, capitalized label', () => {
    assert.equal(formatFieldLabel('lcb_percent'), 'Lcb Percent');
  });
});

describe('truncate', () => {
  it('leaves short text unchanged', () => {
    assert.equal(truncate('Short Name', 24), 'Short Name');
  });

  it('truncates long text and appends an ellipsis', () => {
    const result = truncate('A Very Long Vessel Design Name Indeed', 10);
    assert.equal(result.length, 10);
    assert.ok(result.endsWith('…'));
  });

  it('returns an empty string for falsy input', () => {
    assert.equal(truncate(''), '');
    assert.equal(truncate(null), '');
  });
});