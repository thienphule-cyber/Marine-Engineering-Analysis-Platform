import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

import {
  isNumber,
  isPositive,
  isInRange,
  isValidCoefficient,
  isValidDeadrise,
  isDraftWithinDepth,
  isBeamToLengthReasonable,
  isRequiredSelection,
  validateVesselInput,
} from '../../js/utils/validators.js';

describe('isNumber', () => {
  it('accepts finite numbers', () => {
    assert.equal(isNumber(5).valid, true);
  });

  it('rejects NaN', () => {
    assert.equal(isNumber(NaN).valid, false);
  });

  it('rejects non-number types', () => {
    assert.equal(isNumber('5').valid, false);
  });
});

describe('isPositive', () => {
  it('accepts values greater than zero', () => {
    assert.equal(isPositive(0.01).valid, true);
  });

  it('rejects zero', () => {
    assert.equal(isPositive(0).valid, false);
  });

  it('rejects negative values', () => {
    assert.equal(isPositive(-1).valid, false);
  });
});

describe('isInRange', () => {
  it('accepts a value within range', () => {
    assert.equal(isInRange(5, 0, 10).valid, true);
  });

  it('rejects a value below the range', () => {
    assert.equal(isInRange(-1, 0, 10).valid, false);
  });

  it('rejects a value above the range', () => {
    assert.equal(isInRange(11, 0, 10).valid, false);
  });

  it('accepts inclusive boundaries', () => {
    assert.equal(isInRange(0, 0, 10).valid, true);
    assert.equal(isInRange(10, 0, 10).valid, true);
  });
});

describe('isValidCoefficient', () => {
  it('accepts a typical block coefficient', () => {
    assert.equal(isValidCoefficient(0.45).valid, true);
  });

  it('rejects a coefficient of 1 or greater', () => {
    assert.equal(isValidCoefficient(1).valid, false);
  });

  it('rejects a coefficient at or below 0.1', () => {
    assert.equal(isValidCoefficient(0.1).valid, false);
  });
});

describe('isValidDeadrise', () => {
  it('accepts a typical planing hull deadrise angle', () => {
    assert.equal(isValidDeadrise(18).valid, true);
  });

  it('rejects a negative deadrise', () => {
    assert.equal(isValidDeadrise(-5).valid, false);
  });

  it('rejects a deadrise above 30 degrees', () => {
    assert.equal(isValidDeadrise(35).valid, false);
  });
});

describe('isDraftWithinDepth', () => {
  it('accepts draft less than depth', () => {
    assert.equal(isDraftWithinDepth(1.2, 2.0).valid, true);
  });

  it('rejects draft equal to depth', () => {
    assert.equal(isDraftWithinDepth(2.0, 2.0).valid, false);
  });

  it('rejects draft greater than depth', () => {
    assert.equal(isDraftWithinDepth(2.5, 2.0).valid, false);
  });

  it('rejects a non-positive draft', () => {
    assert.equal(isDraftWithinDepth(0, 2.0).valid, false);
  });
});

describe('isBeamToLengthReasonable', () => {
  it('accepts a typical small-craft length-to-beam ratio', () => {
    assert.equal(isBeamToLengthReasonable(10, 3).valid, true);
  });

  it('flags an unusually low ratio (likely a unit mix-up)', () => {
    assert.equal(isBeamToLengthReasonable(10, 8).valid, false);
  });

  it('flags an unusually high ratio', () => {
    assert.equal(isBeamToLengthReasonable(100, 3).valid, false);
  });
});

describe('isRequiredSelection', () => {
  it('accepts a non-empty selection', () => {
    assert.equal(isRequiredSelection('survey').valid, true);
  });

  it('rejects an empty string', () => {
    assert.equal(isRequiredSelection('').valid, false);
  });

  it('rejects a whitespace-only string', () => {
    assert.equal(isRequiredSelection('   ').valid, false);
  });
});

describe('validateVesselInput', () => {
  const validInput = {
    lwl: 10,
    beam: 3,
    draft: 1.2,
    depth: 2.0,
    cb: 0.45,
    displacement: 4500,
    designSpeed: 18,
    deadrise: 15,
    vesselType: 'survey',
  };

  it('passes for a fully valid vessel input', () => {
    const result = validateVesselInput(validInput);
    assert.equal(result.valid, true);
    assert.deepEqual(result.errors, {});
  });

  it('flags a missing vessel type', () => {
    const result = validateVesselInput({ ...validInput, vesselType: '' });
    assert.equal(result.valid, false);
    assert.ok(result.errors.vesselType);
  });

  it('flags draft exceeding depth', () => {
    const result = validateVesselInput({ ...validInput, draft: 2.5, depth: 2.0 });
    assert.equal(result.valid, false);
    assert.ok(result.errors.draft);
  });

  it('flags an out-of-range block coefficient', () => {
    const result = validateVesselInput({ ...validInput, cb: 1.2 });
    assert.equal(result.valid, false);
    assert.ok(result.errors.cb);
  });

  it('skips deadrise validation when not provided', () => {
    const { deadrise, ...withoutDeadrise } = validInput;
    const result = validateVesselInput(withoutDeadrise);
    assert.equal(result.valid, true);
  });

  it('flags an unreasonable beam-to-length ratio', () => {
    const result = validateVesselInput({ ...validInput, lwl: 10, beam: 9 });
    assert.equal(result.valid, false);
    assert.ok(result.errors.beam);
  });
});