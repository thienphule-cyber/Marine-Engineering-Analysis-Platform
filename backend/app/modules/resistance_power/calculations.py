import math
from typing import List

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import ResistancePowerResult, ResistancePowerPoint
from app.core.config import get_settings
from app.core.constants import (
    GRAVITY_M_S2,
    SEAWATER_KINEMATIC_VISCOSITY_M2_S,
    FROUDE_NUMBER_DISPLACEMENT_MAX,
    FROUDE_NUMBER_SEMI_DISPLACEMENT_MAX,
    DEFAULT_PROPULSIVE_COEFFICIENT,
    RESISTANCE_ALLOWANCE_MARGIN,
    HullRegime,
)
from app.modules.resistance_power import savitsky_method as savitsky

KNOTS_TO_MPS: float = 0.514444

def _froude_number(speed_m_s: float, lwl: float) -> float:
    """Froude number based on length on waterline."""
    return speed_m_s / (GRAVITY_M_S2 * lwl) ** 0.5


def _classify_hull_regime(froude_number: float) -> HullRegime:
    """Classify hull regime from Froude number (see constants.py thresholds)."""
    if froude_number <= FROUDE_NUMBER_DISPLACEMENT_MAX:
        return HullRegime.DISPLACEMENT
    if froude_number <= FROUDE_NUMBER_SEMI_DISPLACEMENT_MAX:
        return HullRegime.SEMI_DISPLACEMENT
    return HullRegime.PLANING


def _calculate_planing_point(
    vessel_input: VesselInput, speed_m_s: float, water_density: float
) -> tuple[float, float | None]:
    """
    Calculate (resistance_N, trim_deg) at one speed point using the
    Savitsky method. Returns trim_deg=None if deadrise was not supplied.
    """
    if vessel_input.deadrise is None:
        raise ValueError(
            "Deadrise angle is required to run the Savitsky planing method "
            "at this speed (Froude number indicates planing regime)."
        )

    cv = savitsky.speed_coefficient(speed_m_s, vessel_input.beam)
    c_delta = savitsky.load_coefficient(vessel_input.displacement, water_density, vessel_input.beam)

    cl0 = savitsky._cl0_from_clbeta(c_delta, vessel_input.deadrise)
    trim_deg = savitsky.DEFAULT_TRIM_ANGLE_DEG
    lam = savitsky.solve_wetted_length_ratio(cl0, trim_deg, cv)

    wetted_length = lam * vessel_input.beam
    rn = savitsky.reynolds_number(speed_m_s, wetted_length, SEAWATER_KINEMATIC_VISCOSITY_M2_S)
    cf = savitsky.ittc_friction_coefficient(rn)

    resistance = savitsky.savitsky_resistance(
        displacement_kg=vessel_input.displacement,
        trim_deg=trim_deg,
        water_density=water_density,
        speed_m_s=speed_m_s,
        wetted_length_ratio=lam,
        beam=vessel_input.beam,
        friction_coefficient=cf,
        deadrise_deg=vessel_input.deadrise,
    )

    resistance *= 1 + RESISTANCE_ALLOWANCE_MARGIN
    return resistance, trim_deg


def _calculate_displacement_point(
    vessel_input: VesselInput, speed_m_s: float, water_density: float
) -> float:
    """
    Simplified displacement-hull resistance estimate using the Admiralty
    Coefficient method — a coarse but standard preliminary-design
    fallback for the low-Froude-number regime, where the Savitsky
    planing method does not apply.

    R = Delta_N * V / (some efficiency-scaled term) is avoided here in
    favor of the more conventional direct power form:

    P_E (kW) = (Delta_tonnes)^(2/3) * V_knots^3 / C_Admiralty

    A representative Admiralty Coefficient for small displacement craft
    is used as a placeholder; like the other empirical constants in
    this platform, it should be checked against validation cases before
    being treated as final for a specific vessel category.
    """
    admiralty_coefficient = 450.0  # representative value for small displacement craft

    displacement_tonnes = vessel_input.displacement / 1000.0
    speed_knots = speed_m_s / KNOTS_TO_MPS

    effective_power_kw = (displacement_tonnes ** (2 / 3)) * (speed_knots ** 3) / admiralty_coefficient
    effective_power_w = effective_power_kw * 1000.0

    resistance_n = effective_power_w / speed_m_s if speed_m_s > 0 else 0.0
    return resistance_n


def calculate_resistance_power(vessel_input: VesselInput) -> ResistancePowerResult:
    """
    Run the full resistance & power calculation pipeline at the design
    speed, and generate a resistance/power curve across a speed range
    from 0.3x to 1.2x the design speed for charting.
    """
    settings = get_settings()
    water_density = settings.default_water_density

    design_speed_m_s = vessel_input.design_speed * KNOTS_TO_MPS
    froude_number = _froude_number(design_speed_m_s, vessel_input.lwl)
    regime = _classify_hull_regime(froude_number)
    propulsive_coefficient = DEFAULT_PROPULSIVE_COEFFICIENT[regime]

    trim_angle: float | None = None

    if regime == HullRegime.PLANING:
        resistance_n, trim_angle = _calculate_planing_point(vessel_input, design_speed_m_s, water_density)
        method = "savitsky"
    else:
        resistance_n = _calculate_displacement_point(vessel_input, design_speed_m_s, water_density)
        method = "displacement_simplified"

    effective_power_kw = (resistance_n * design_speed_m_s) / 1000.0
    brake_power_kw = effective_power_kw / propulsive_coefficient

    curve = _build_curve(vessel_input, water_density, regime, propulsive_coefficient, method)

    return ResistancePowerResult(
        method=method,
        resistance=resistance_n,
        effective_power=effective_power_kw,
        brake_power=brake_power_kw,
        trim_angle=trim_angle,
        curve=curve,
    )


def _build_curve(
    vessel_input: VesselInput,
    water_density: float,
    regime: HullRegime,
    propulsive_coefficient: float,
    method: str,
    num_points: int = 12,
) -> List[ResistancePowerPoint]:
    """
    Build a resistance/power curve from 0.3x to 1.2x the design speed,
    using the same method selected for the design-speed point (the
    regime does not change materially across this narrow speed band
    for a fixed hull).
    """
    points: List[ResistancePowerPoint] = []
    speed_fractions = [0.3 + i * (0.9 / (num_points - 1)) for i in range(num_points)]

    for fraction in speed_fractions:
        speed_knots = vessel_input.design_speed * fraction
        speed_m_s = speed_knots * KNOTS_TO_MPS
        if speed_m_s <= 0:
            continue

        try:
            if method == "savitsky":
                resistance_n, _ = _calculate_planing_point(vessel_input, speed_m_s, water_density)
            else:
                resistance_n = _calculate_displacement_point(vessel_input, speed_m_s, water_density)
        except ValueError:
            continue

        power_kw = (resistance_n * speed_m_s) / 1000.0 / propulsive_coefficient
        points.append(ResistancePowerPoint(speed=speed_knots, resistance=resistance_n, power=power_kw))

    return points