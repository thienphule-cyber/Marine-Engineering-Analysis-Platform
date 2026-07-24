"""
Unit tests for the resistance & power module.

Covers the Savitsky formula functions, hull regime classification,
and the orchestration layer for both the planing and displacement
resistance paths.
"""

import pytest

from app.modules.resistance_power import savitsky_method as savitsky
from app.modules.resistance_power.calculations import (
    calculate_resistance_power,
    _froude_number,
    _classify_hull_regime,
)
from app.api.schemas.vessel_input import VesselInput
from app.core.constants import HullRegime


def _build_vessel_input(**overrides) -> VesselInput:
    defaults = dict(
        lwl=10.0,
        beam=3.0,
        draft=1.0,
        depth=1.6,
        cb=0.45,
        cp=0.62,
        cm=0.72,
        cwp=0.78,
        displacement=4500.0,
        design_speed=25.0,
        deadrise=15.0,
        vessel_type="survey",
    )
    defaults.update(overrides)
    return VesselInput(**defaults)


# ==========================================================
# savitsky_method.py — pure function tests
# ==========================================================

def test_speed_coefficient_positive():
    cv = savitsky.speed_coefficient(speed_m_s=10.0, beam=3.0)
    assert cv > 0


def test_load_coefficient_positive():
    c_delta = savitsky.load_coefficient(displacement_kg=4500.0, water_density=1025.0, beam=3.0)
    assert c_delta > 0


def test_cl0_from_clbeta_recovers_higher_or_equal_value():
    cl_beta = 0.35
    cl0 = savitsky._cl0_from_clbeta(cl_beta, deadrise_deg=15.0)
    assert cl0 >= cl_beta


def test_cl0_from_clbeta_rejects_non_positive_input():
    with pytest.raises(ValueError):
        savitsky._cl0_from_clbeta(0.0, deadrise_deg=15.0)


def test_solve_wetted_length_ratio_positive():
    lam = savitsky.solve_wetted_length_ratio(cl0=0.5, trim_deg=4.0, cv=3.0)
    assert lam > 0


def test_ittc_friction_coefficient_decreases_with_reynolds_number():
    cf_low_rn = savitsky.ittc_friction_coefficient(1e6)
    cf_high_rn = savitsky.ittc_friction_coefficient(1e8)
    assert cf_high_rn < cf_low_rn


def test_savitsky_resistance_is_positive():
    resistance = savitsky.savitsky_resistance(
        displacement_kg=4500.0,
        trim_deg=4.0,
        water_density=1025.0,
        speed_m_s=12.0,
        wetted_length_ratio=2.5,
        beam=3.0,
        friction_coefficient=0.003,
        deadrise_deg=15.0,
    )
    assert resistance > 0


# ==========================================================
# calculations.py — regime classification tests
# ==========================================================

def test_froude_number_scales_with_speed():
    low = _froude_number(speed_m_s=2.0, lwl=10.0)
    high = _froude_number(speed_m_s=8.0, lwl=10.0)
    assert high > low


def test_classify_hull_regime_boundaries():
    assert _classify_hull_regime(0.2) == HullRegime.DISPLACEMENT
    assert _classify_hull_regime(0.7) == HullRegime.SEMI_DISPLACEMENT
    assert _classify_hull_regime(1.5) == HullRegime.PLANING


# ==========================================================
# calculations.py — orchestration tests
# ==========================================================

def test_calculate_resistance_power_planing_regime():
    # High design speed relative to LWL pushes Froude number into planing.
    vessel_input = _build_vessel_input(design_speed=28.0, deadrise=15.0)
    result = calculate_resistance_power(vessel_input)

    assert result.method == "savitsky"
    assert result.resistance > 0
    assert result.brake_power > 0
    assert result.trim_angle is not None
    assert len(result.curve) > 0


def test_calculate_resistance_power_displacement_regime():
    # Low design speed relative to LWL keeps Froude number in displacement range.
    vessel_input = _build_vessel_input(design_speed=6.0)
    result = calculate_resistance_power(vessel_input)

    assert result.method == "displacement_simplified"
    assert result.resistance > 0
    assert result.trim_angle is None


def test_calculate_resistance_power_raises_without_deadrise_in_planing_regime():
    vessel_input = _build_vessel_input(design_speed=28.0, deadrise=None)
    with pytest.raises(ValueError):
        calculate_resistance_power(vessel_input)


def test_resistance_power_curve_speeds_are_increasing():
    vessel_input = _build_vessel_input(design_speed=28.0, deadrise=15.0)
    result = calculate_resistance_power(vessel_input)

    speeds = [point.speed for point in result.curve]
    assert speeds == sorted(speeds)