import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

import {
  metersToFeet,
  feetToMeters,
  knotsToMps,
  mpsToKnots,
  knotsToKmh,
  kmhToKnots,
  kgToLongTons,
  longTonsToKg,
  kgToLb,
  lbToKg,
  kwToHp,
  hpToKw,
  densityKgM3ToLbFt3,
  densityLbFt3ToKgM3,
  degToRad,
  radToDeg,
  convert,
} from '../../js/utils/unit-conversion.js';

describe('unit-conversion: length', () => {
  it('converts meters to feet', () => {
    assert.ok(Math.abs(metersToFeet(1) - 3.28084) < 1e-4);
  });

  it('converts feet to meters', () => {
    assert.ok(Math.abs(feetToMeters(3.28084) - 1) < 1e-4);
  });

  it('round-trips meters -> feet -> meters', () => {
    const original = 12.5;
    const roundTripped = feetToMeters(metersToFeet(original));
    assert.ok(Math.abs(roundTripped - original) < 1e-6);
  });
});

describe('unit-conversion: speed', () => {
  it('converts knots to m/s', () => {
    assert.ok(Math.abs(knotsToMps(1) - 0.514444) < 1e-5);
  });

  it('converts m/s to knots', () => {
    assert.ok(Math.abs(mpsToKnots(0.514444) - 1) < 1e-4);
  });

  it('converts knots to km/h', () => {
    assert.ok(Math.abs(knotsToKmh(10) - 18.52) < 1e-6);
  });

  it('converts km/h to knots', () => {
    assert.ok(Math.abs(kmhToKnots(18.52) - 10) < 1e-4);
  });
});

describe('unit-conversion: mass', () => {
  it('converts kg to long tons', () => {
    assert.ok(Math.abs(kgToLongTons(1016.05) - 1) < 1e-4);
  });

  it('converts long tons to kg', () => {
    assert.ok(Math.abs(longTonsToKg(1) - 1016.05) < 1e-2);
  });

  it('converts kg to lb', () => {
    assert.ok(Math.abs(kgToLb(1) - 2.20462) < 1e-4);
  });

  it('converts lb to kg', () => {
    assert.ok(Math.abs(lbToKg(2.20462) - 1) < 1e-4);
  });
});

describe('unit-conversion: power', () => {
  it('converts kW to metric hp', () => {
    assert.ok(Math.abs(kwToHp(1) - 1.35962) < 1e-4);
  });

  it('converts hp to kW', () => {
    assert.ok(Math.abs(hpToKw(1.35962) - 1) < 1e-4);
  });
});

describe('unit-conversion: density', () => {
  it('converts kg/m3 to lb/ft3', () => {
    assert.ok(Math.abs(densityKgM3ToLbFt3(1000) - 62.428) < 1e-2);
  });

  it('converts lb/ft3 to kg/m3', () => {
    assert.ok(Math.abs(densityLbFt3ToKgM3(62.428) - 1000) < 1);
  });
});

describe('unit-conversion: angle', () => {
  it('converts degrees to radians', () => {
    assert.ok(Math.abs(degToRad(180) - Math.PI) < 1e-9);
  });

  it('converts radians to degrees', () => {
    assert.ok(Math.abs(radToDeg(Math.PI) - 180) < 1e-9);
  });
});

describe('unit-conversion: convert() dispatcher', () => {
  it('returns the same value when fromUnit === toUnit', () => {
    assert.equal(convert(42, 'm', 'm'), 42);
  });

  it('dispatches to the correct conversion function', () => {
    assert.ok(Math.abs(convert(1, 'm', 'ft') - 3.28084) < 1e-4);
  });

  it('throws on an unsupported conversion pair', () => {
    assert.throws(() => convert(1, 'm', 'kg'), /Unsupported unit conversion/);
  });
});