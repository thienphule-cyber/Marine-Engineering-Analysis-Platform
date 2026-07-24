# Reference Data Comparison — Validation Methodology

## Purpose

This document defines the validation approach used to assess the reliability of the Engineering Analysis Engine (Module 1). Since the platform relies on parametric/empirical formulas rather than first-principles hull geometry integration, validation against known reference vessels is essential to demonstrate that results fall within acceptable preliminary design accuracy.

## Validation Approach

Each calculation module (hydrostatics, resistance & power, weight estimation) is validated independently by comparing platform output against published or documented reference data for vessels of similar type, size, and hull form category.

The validation process follows three steps:

1. **Select reference vessels** — small craft with publicly available or literature-documented principal parameters and known performance results (e.g., from design textbooks, published case studies, or model test data).
2. **Run the platform** using the reference vessel's principal parameters as parametric input.
3. **Compare platform output** against the reference vessel's documented results and compute the percentage deviation.

## Reference Vessel Selection Criteria

Reference vessels used for validation should meet the following criteria:

- Principal dimensions and form coefficients are documented or derivable.
- Vessel type and hull form (planing / semi-displacement / displacement) are known, matching the applicable range of the platform's methods.
- At least one documented performance result is available for comparison (e.g., displacement, resistance/power at a given speed, or estimated lightship weight).

## Validation Metrics

For each comparison, the following is recorded:

| Field | Description |
|-------|-------------|
| Parameter | The specific output being validated (e.g., displacement, KB, resistance at design speed, LWT) |
| Reference Value | Value from the reference source |
| Platform Output | Value computed by the platform |
| Deviation (%) | `(Platform − Reference) / Reference × 100` |
| Assessment | Within tolerance / outside tolerance, with brief notes |

### Acceptance Tolerance

Given the preliminary/concept design nature of the platform, the following deviation ranges are considered acceptable, consistent with standard practice for parametric preliminary design tools:

| Module | Acceptable Deviation |
|--------|----------------------|
| Hydrostatics (displacement, KB, BMt) | ±5% |
| Resistance & Power | ±10–15% |
| Weight Estimation | ±10–15% |

Deviations outside these ranges are flagged and investigated — either as a limitation of the empirical method for that vessel category, or as an input/assumption discrepancy.

## Validation Case Log

This section is populated as reference vessels are validated during development. Each entry follows the template below.

### Case V-01: [Reference Vessel Name / Source]

**Reference source:** [e.g., textbook example, published paper, design handbook]

**Principal parameters used as input:**

| Parameter | Value | Unit |
|-----------|-------|------|
| LWL | | m |
| B | | m |
| T | | m |
| Cb | | - |
| Δ (reference) | | kg |
| Vessel type | | - |

**Comparison results:**

| Parameter | Reference Value | Platform Output | Deviation (%) | Assessment |
|-----------|------------------|------------------|----------------|------------|
| Displacement | | | | |
| KB | | | | |
| BMt | | | | |
| Resistance @ design speed | | | | |
| Brake power @ design speed | | | | |
| Lightship weight | | | | |

**Notes:** [Discussion of any deviations, possible causes, and whether within acceptable tolerance]

---

*(Additional cases follow the same template: Case V-02, Case V-03, etc.)*

## Limitations of Validation

- Reference data for small craft is often limited in public literature, particularly for resistance/power and detailed weight breakdowns; validation coverage may therefore be partial, focusing on the parameters with available reference data.
- Reference vessels may differ slightly in hull form detail (e.g., exact deadrise variation along length) from the constant-deadrise assumption used in the Savitsky method; this is noted as a source of expected deviation, not a platform error.
- Validation demonstrates accuracy within the tested range of vessel size and type; results should not be extrapolated to vessel categories outside this range without further validation.

## Conclusion

[To be completed after validation cases are executed — summarize overall accuracy trend across modules, and confirm whether the platform's outputs are considered reliable for preliminary design decision-making within the demonstrated range.]