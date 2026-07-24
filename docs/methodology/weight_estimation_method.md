# Weight Estimation — Methodology

## Purpose

This module estimates the lightship weight and its distribution across major weight groups for a small vessel at the preliminary design stage, using parametric input rather than detailed structural drawings.

## Method

A **parametric/statistical weight estimation approach** is used, following the traditional naval architecture practice of estimating weight groups as empirical functions of principal dimensions, displacement, and vessel type. This approach is standard for concept design stages where detailed structural scantlings are not yet available.

## Weight Groups

The lightship weight is estimated as the sum of the following groups:

| Group | Description |
|-------|-------------|
| Structure (Hull) | Hull shell, framing, decks |
| Outfit & Furnishing | Deck equipment, accommodation, fittings |
| Machinery | Propulsion machinery, shafting, auxiliary systems |
| Electrical | Electrical systems and distribution |
| Margin | Design margin / growth allowance |

## Input Parameters

| Symbol | Description | Unit |
|--------|-------------|------|
| LWL    | Length on waterline | m |
| B      | Beam | m |
| D      | Depth | m |
| Δ      | Total displacement | kg |
| PB     | Installed brake power (from Resistance/Power module) | kW |
| Vessel type | Category (e.g., survey vessel, fishing boat) | - |

## Core Calculations

### Structural Weight

Estimated using a parametric formula based on principal dimensions:

Ws = Cs × LWL × B × D


Where `Cs` is an empirical structural weight coefficient dependent on vessel type and construction material (e.g., aluminum, GRP, steel), documented in `constants.py`.

### Outfit & Furnishing Weight

Estimated as a function of LWL and vessel type, using empirical unit weight coefficients (weight per unit length or per unit deck area):

Wo = Co × LWL


### Machinery Weight

Estimated from installed brake power using a specific weight coefficient (kg/kW), dependent on engine type (typically diesel for small craft):

Wm = Cm × PB


### Electrical Weight

Estimated as a percentage of the sum of structure, outfit, and machinery weight, based on typical small craft statistical ratios:

We = Ce × (Ws + Wo + Wm)


### Design Margin

A design margin is applied to account for estimation uncertainty at the preliminary stage:

Wmargin = Cmargin × (Ws + Wo + Wm + We)


Typical margin range: 5–10%, adjustable by the user.

### Total Lightship Weight

LWT = Ws + Wo + Wm + We + Wmargin


## Deadweight and Displacement Check

The estimated lightship weight is compared against the target displacement (input or derived from hydrostatics) to verify consistency:

DWT = Δ_target − LWT


A large discrepancy between estimated LWT and target displacement flags the design for review (handled in `design_management`).

## Assumptions and Limitations

- Weight coefficients are statistical approximations derived from small craft design references and are most reliable for vessels within a similar size and type range as the calibration data.
- The method does not account for detailed structural scantlings, specific equipment lists, or vendor-supplied machinery weights.
- Accuracy is appropriate for concept-stage comparison between design alternatives, not for final weight control.

## References

- Parametric weight estimation coefficients follow standard small craft and preliminary ship design practice (e.g., Principles of Naval Architecture, Lamb's Ship Design and Construction, and small craft design handbooks).
- Coefficient values and their applicable vessel-type ranges are documented inline in `backend/app/modules/weight_estimation/calculations.py`.