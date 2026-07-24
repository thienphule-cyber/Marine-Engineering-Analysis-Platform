/**
 * Unit Conversion Utilities
 * Handles conversions between metric and imperial units commonly
 * used in preliminary marine vessel design (length, speed, mass,
 * power, density). All internal calculations in the platform use
 * SI units (m, kg, kW, kg/m³); these helpers are for display and
 * user input convenience only.
 */

/* ---- Length ---- */

/** @param {number} meters @returns {number} feet */
export function metersToFeet(meters) {
  return meters * 3.28084;
}

/** @param {number} feet @returns {number} meters */
export function feetToMeters(feet) {
  return feet / 3.28084;
}

/* ---- Speed ---- */

/** @param {number} knots @returns {number} meters per second */
export function knotsToMps(knots) {
  return knots * 0.514444;
}

/** @param {number} mps @returns {number} knots */
export function mpsToKnots(mps) {
  return mps / 0.514444;
}

/** @param {number} knots @returns {number} km/h */
export function knotsToKmh(knots) {
  return knots * 1.852;
}

/** @param {number} kmh @returns {number} knots */
export function kmhToKnots(kmh) {
  return kmh / 1.852;
}

/* ---- Mass ---- */

/** @param {number} kg @returns {number} long tons (2240 lb) */
export function kgToLongTons(kg) {
  return kg / 1016.05;
}

/** @param {number} longTons @returns {number} kg */
export function longTonsToKg(longTons) {
  return longTons * 1016.05;
}

/** @param {number} kg @returns {number} lb */
export function kgToLb(kg) {
  return kg * 2.20462;
}

/** @param {number} lb @returns {number} kg */
export function lbToKg(lb) {
  return lb / 2.20462;
}

/* ---- Power ---- */

/** @param {number} kw @returns {number} metric horsepower */
export function kwToHp(kw) {
  return kw * 1.35962;
}

/** @param {number} hp @returns {number} kW */
export function hpToKw(hp) {
  return hp / 1.35962;
}

/* ---- Density ---- */

/** @param {number} kgPerM3 @returns {number} lb per ft³ */
export function densityKgM3ToLbFt3(kgPerM3) {
  return kgPerM3 * 0.062428;
}

/** @param {number} lbPerFt3 @returns {number} kg/m³ */
export function densityLbFt3ToKgM3(lbPerFt3) {
  return lbPerFt3 / 0.062428;
}

/* ---- Angle ---- */

/** @param {number} degrees @returns {number} radians */
export function degToRad(degrees) {
  return (degrees * Math.PI) / 180;
}

/** @param {number} radians @returns {number} degrees */
export function radToDeg(radians) {
  return (radians * 180) / Math.PI;
}

/* ---- Generic dispatcher ----
   Useful when a value's unit is stored as data (e.g. from a preset
   or API response) and needs converting without knowing the pair
   of functions to call ahead of time. */

const CONVERSION_TABLE = {
  'm->ft': metersToFeet,
  'ft->m': feetToMeters,
  'kn->mps': knotsToMps,
  'mps->kn': mpsToKnots,
  'kn->kmh': knotsToKmh,
  'kmh->kn': kmhToKnots,
  'kg->lt': kgToLongTons,
  'lt->kg': longTonsToKg,
  'kg->lb': kgToLb,
  'lb->kg': lbToKg,
  'kw->hp': kwToHp,
  'hp->kw': hpToKw,
  'deg->rad': degToRad,
  'rad->deg': radToDeg,
};

/**
 * Convert a value using a "from->to" unit key (see CONVERSION_TABLE).
 * @param {number} value
 * @param {string} fromUnit
 * @param {string} toUnit
 * @returns {number}
 * @throws {Error} if the conversion pair is not supported
 */
export function convert(value, fromUnit, toUnit) {
  if (fromUnit === toUnit) return value;
  const key = `${fromUnit}->${toUnit}`;
  const fn = CONVERSION_TABLE[key];
  if (!fn) {
    throw new Error(`Unsupported unit conversion: ${fromUnit} -> ${toUnit}`);
  }
  return fn(value);
}