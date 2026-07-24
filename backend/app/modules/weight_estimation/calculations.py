"""
Weight Estimation — calculation orchestration.

Applies the parametric weight-group formulas from
docs/methodology/weight_estimation_method.md, using vessel-type-specific
coefficients from app.core.constants.WEIGHT_COEFFICIENTS. Computes
resistance & power internally to obtain brake power for the machinery
weight estimate.
"""

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import WeightEstimationResult, WeightBreakdown
from app.core.constants import WEIGHT_COEFFICIENTS, DEFAULT_WEIGHT_MARGIN_FRACTION, VALIDATION_TOLERANCE_PERCENT
from app.modules.resistance_power.calculations import calculate_resistance_power


def _structural_weight(lwl: float, beam: float, depth: float, cs: float) -> float:
    """Ws = Cs x LWL x B x D   (kg)"""
    return cs * lwl * beam * depth


def _outfit_weight(lwl: float, co: float) -> float:
    """Wo = Co x LWL   (kg)"""
    return co * lwl


def _machinery_weight(brake_power_kw: float, cm_machinery: float) -> float:
    """Wm = Cm x PB   (kg)"""
    return cm_machinery * brake_power_kw


def _electrical_weight(ws: float, wo: float, wm: float, ce: float) -> float:
    """We = Ce x (Ws + Wo + Wm)   (kg)"""
    return ce * (ws + wo + wm)


def _margin_weight(ws: float, wo: float, wm: float, we: float, margin_fraction: float) -> float:
    """W_margin = Cmargin x (Ws + Wo + Wm + We)   (kg)"""
    return margin_fraction * (ws + wo + wm + we)


def calculate_weight_estimation(vessel_input: VesselInput) -> WeightEstimationResult:
    """
    Run the full weight estimation pipeline for a given parametric
    vessel input, and check consistency against the target displacement.

    Raises:
        ValueError: if the vessel type has no configured weight
            coefficients, or if resistance/power calculation fails
            (propagated from calculate_resistance_power).
    """
    coefficients = WEIGHT_COEFFICIENTS.get(vessel_input.vessel_type)
    if coefficients is None:
        raise ValueError(f"No weight coefficients configured for vessel type: {vessel_input.vessel_type}")

    resistance_power = calculate_resistance_power(vessel_input)

    ws = _structural_weight(vessel_input.lwl, vessel_input.beam, vessel_input.depth, coefficients["cs"])
    wo = _outfit_weight(vessel_input.lwl, coefficients["co"])
    wm = _machinery_weight(resistance_power.brake_power, coefficients["cm_machinery"])
    we = _electrical_weight(ws, wo, wm, coefficients["ce"])
    margin = _margin_weight(ws, wo, wm, we, DEFAULT_WEIGHT_MARGIN_FRACTION)

    lightship_weight = ws + wo + wm + we + margin
    deadweight_estimate = vessel_input.displacement - lightship_weight

    deviation_percent = abs(deadweight_estimate) / vessel_input.displacement * 100
    consistency_flag = deviation_percent > VALIDATION_TOLERANCE_PERCENT["weight_estimation"]

    return WeightEstimationResult(
        lightship_weight=lightship_weight,
        margin=margin,
        breakdown=WeightBreakdown(
            structure=ws,
            outfit=wo,
            machinery=wm,
            electrical=we,
            margin=margin,
        ),
        target_displacement=vessel_input.displacement,
        deadweight_estimate=deadweight_estimate,
        consistency_flag=consistency_flag,
    )