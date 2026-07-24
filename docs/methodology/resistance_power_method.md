# Resistance and Power Prediction — Methodology

## Purpose

This module estimates the calm-water resistance and required propulsion power of a small vessel at the preliminary design stage, based on parametric input.

## Method Selection

Small craft covered by this platform are assumed to operate in the **planing or semi-displacement regime**. The **Savitsky method** is used as the primary resistance/power prediction method, as it is widely validated for planing hulls and requires only parametric input (no hull surface geometry).

For vessels operating in the displacement regime (low Froude number), a simplified displacement-hull resistance estimate (e.g., based on residuary resistance coefficients from standard series data) may be applied as a secondary method. Method selection is determined automatically based on the vessel's speed-length ratio / Froude number.

## Input Parameters

| Symbol | Description | Unit |
|--------|-------------|------|
| Δ      | Displacement | kg |
| B      | Beam (chine beam for planing hulls) | m |
| LCG    | Longitudinal center of gravity from transom | m |
| β      | Deadrise angle | degrees |
| V      | Design speed | m/s or knots |
| ρ      | Water density | kg/m³ |
| ν      | Kinematic viscosity of water | m²/s |

## Savitsky Method — Core Steps

### 1. Speed Coefficient

Cv = V / √(g × B)


### 2. Load Coefficient

CΔ = Δ / (ρ × g × B³)


### 3. Trim Angle and Wetted Length Estimation

The Savitsky planing equations are solved iteratively to determine:
- Trim angle (τ)
- Mean wetted length-to-beam ratio (λ)

using the load coefficient, speed coefficient, and deadrise angle.

### 4. Frictional Resistance

Frictional resistance is computed using the ITTC 1957 friction line:

Cf = 0.075 / (log10(Rn) − 2)²


Where `Rn` is the Reynolds number based on wetted length.

### 5. Total Resistance

Rt = Rf + Rp


Where:
- `Rf` = frictional resistance component
- `Rp` = pressure (residuary) resistance component, derived from the Savitsky trim/lift solution

### 6. Effective Power

PE = Rt × V


### 7. Brake Power Estimation

Effective power is converted to estimated brake power using an assumed propulsive coefficient (ηD), adjustable by the user or defaulted based on vessel type:

PB = PE / ηD


## Assumptions and Limitations

- The Savitsky method is validated primarily for **prismatic planing hulls** with deadrise angles typically between 10° and 30°.
- Results are indicative for preliminary design comparison purposes, not for final propulsion system sizing.
- Appendage resistance, added resistance in waves, and air resistance are not included in the base calculation; allowance margins may be applied as a simplified percentage addition.
- For displacement-mode vessels, a separate simplified method is used and documented in `savitsky_method.py` alongside the alternative displacement resistance function.

## References

- Savitsky, D. (1964). *Hydrodynamic Design of Planing Hulls.* Marine Technology.
- ITTC 1957 Model-Ship Correlation Line.
- Method implementation and coefficient tables are documented inline in `backend/app/modules/resistance_power/savitsky_method.py`.