# Hydrostatics — Methodology

## Purpose

This module estimates the hydrostatic properties of a vessel at the preliminary design stage, using parametric principal dimensions and form coefficients as input, without requiring a full hull surface model.

## Input Parameters

| Symbol | Description | Unit |
|--------|-------------|------|
| LWL    | Length on waterline | m |
| B      | Beam (waterline) | m |
| T      | Draft | m |
| D      | Depth | m |
| Cb     | Block coefficient | - |
| Cp     | Prismatic coefficient | - |
| Cm     | Midship coefficient | - |
| Cwp    | Waterplane coefficient | - |
| ρ      | Water density | kg/m³ |

If Cwp or Cm are not provided by the user, they are estimated from Cb using standard empirical relations for small craft (documented in `constants.py`).

## Core Calculations

### Displacement Volume

∇ = LWL × B × T × Cb


### Displacement Mass

Δ = ρ × ∇


### Waterplane Area

Awp = LWL × B × Cwp


### Midship Section Area

Am = B × T × Cm


### Longitudinal Center of Buoyancy (LCB)

Estimated as percentage of LWL from midship, using empirical Cp-based approximation:

LCB (%LWL) = f(Cp)


The specific empirical curve/coefficient used is documented in `formulas.py` and referenced against standard preliminary design literature (e.g., Series 60, small craft resistance references).

### Longitudinal Center of Flotation (LCF)

Approximated from Cwp using empirical relations for small craft waterplanes.

### Transverse Metacentric Radius (BMt)

BMt = It / ∇


Where `It` is the transverse moment of inertia of the waterplane, approximated as:

It ≈ Cit × LWL × B³


`Cit` is an empirical coefficient dependent on Cwp (documented in `formulas.py`).

### Vertical Center of Buoyancy (KB)

Approximated using Normand's or Morrish's formula for small craft:

KB ≈ T × (Cb / (Cb + Cwp)) [Morrish approximation]


## Assumptions and Limitations

- All formulas are empirical/statistical approximations suitable for **concept/preliminary design**, not detailed design.
- Results assume a conventional monohull form (planing or semi-displacement small craft).
- Accuracy is expected within typical preliminary design tolerance (±5–10%) when compared against known reference vessels.
- The engine does not perform numerical integration over an actual hull surface; it relies entirely on parametric coefficients supplied or estimated.

## References

- Formulas and empirical coefficients are based on standard naval architecture preliminary design references (e.g., Principles of Naval Architecture, Lamb's Ship Design and Construction, and small craft design handbooks).
- Exact coefficient sources and applicable ranges are documented inline in `backend/app/modules/hydrostatics/formulas.py`.