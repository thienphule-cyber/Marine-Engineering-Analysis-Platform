/**
 * Validation Utilities
 * Client-side validation for vessel input parameters, applied
 * before sending data to the backend. Ranges reflect physically
 * reasonable values for small craft at the preliminary design
 * stage — not hard engineering limits, but sanity guards to catch
 * obvious data-entry errors early.
 */

/**
 * @typedef {{ valid: boolean, message?: string }} ValidationResult
 */

/**
 * Validate that a value is a finite number.
 * @param {*} value
 * @returns {ValidationResult}
 */
export function isNumber(value) {
  if (typeof value !== 'number' || Number.isNaN(value) || !Number.isFinite(value)) {
    return { valid: false, message: 'Must be a valid number.' };
  }
  return { valid: true };
}

/**
 * Validate that a numeric value is strictly positive.
 * @param {number} value
 * @returns {ValidationResult}
 */
export function isPositive(value) {
  const base = isNumber(value);
  if (!base.valid) return base;
  return value > 0 ? { valid: true } : { valid: false, message: 'Must be greater than zero.' };
}

/**
 * Validate that a numeric value falls within an inclusive range.
 * @param {number} value
 * @param {number} min
 * @param {number} max
 * @returns {ValidationResult}
 */
export function isInRange(value, min, max) {
  const base = isNumber(value);
  if (!base.valid) return base;
  if (value < min || value > max) {
    return { valid: false, message: `Must be between ${min} and ${max}.` };
  }
  return { valid: true };
}

/**
 * Validate a form coefficient (Cb, Cp, Cm, Cwp), which by naval
 * architecture convention must fall strictly between 0 and 1.
 * @param {number} value
 * @returns {ValidationResult}
 */
export function isValidCoefficient(value) {
  const base = isNumber(value);
  if (!base.valid) return base;
  if (value <= 0.1 || value >= 0.999) {
    return { valid: false, message: 'Must be between 0.1 and 0.999.' };
  }
  return { valid: true };
}

/**
 * Validate deadrise angle for planing/semi-displacement small craft.
 * Typical range for the Savitsky method is roughly 0-30 degrees.
 * @param {number} value
 * @returns {ValidationResult}
 */
export function isValidDeadrise(value) {
  return isInRange(value, 0, 30);
}

/**
 * Cross-field check: draft should not exceed depth.
 * @param {number} draft
 * @param {number} depth
 * @returns {ValidationResult}
 */
export function isDraftWithinDepth(draft, depth) {
  const draftCheck = isPositive(draft);
  if (!draftCheck.valid) return draftCheck;
  const depthCheck = isPositive(depth);
  if (!depthCheck.valid) return depthCheck;
  if (draft >= depth) {
    return { valid: false, message: 'Draft must be less than depth.' };
  }
  return { valid: true };
}

/**
 * Cross-field check: beam should be physically reasonable relative
 * to length (catches unit-entry mistakes, e.g. beam entered in feet
 * while length is in meters).
 * @param {number} lwl
 * @param {number} beam
 * @returns {ValidationResult}
 */
export function isBeamToLengthReasonable(lwl, beam) {
  const lwlCheck = isPositive(lwl);
  if (!lwlCheck.valid) return lwlCheck;
  const beamCheck = isPositive(beam);
  if (!beamCheck.valid) return beamCheck;
  const ratio = lwl / beam;
  if (ratio < 1.5 || ratio > 12) {
    return { valid: false, message: 'Length-to-beam ratio looks unusual — check units.' };
  }
  return { valid: true };
}

/**
 * Validate that a required select field has a non-empty value.
 * @param {string} value
 * @returns {ValidationResult}
 */
export function isRequiredSelection(value) {
  return value && value.trim() !== ''
    ? { valid: true }
    : { valid: false, message: 'Please make a selection.' };
}

/**
 * Run the full set of cross-field checks on a collected vessel
 * input object (as produced by collectFormData in vessel-input-form.js).
 * @param {object} data
 * @returns {{ valid: boolean, errors: Record<string, string> }}
 */
export function validateVesselInput(data) {
  const errors = {};

  const checks = {
    lwl: isPositive(data.lwl),
    beam: isPositive(data.beam),
    draft: isDraftWithinDepth(data.draft, data.depth),
    depth: isPositive(data.depth),
    cb: isValidCoefficient(data.cb),
    displacement: isPositive(data.displacement),
    designSpeed: isPositive(data.designSpeed),
    vesselType: isRequiredSelection(data.vesselType),
  };

  if (data.deadrise !== undefined && data.deadrise !== null && data.deadrise !== '') {
    checks.deadrise = isValidDeadrise(data.deadrise);
  }

  Object.entries(checks).forEach(([field, result]) => {
    if (!result.valid) errors[field] = result.message;
  });

  const beamRatioCheck = isBeamToLengthReasonable(data.lwl, data.beam);
  if (!beamRatioCheck.valid) {
    errors.beam = errors.beam || beamRatioCheck.message;
  }

  return { valid: Object.keys(errors).length === 0, errors };
}