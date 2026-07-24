"""
Unit tests for the hydrostatics module.

Covers both the pure formula functions (formulas.py) and the
orchestration layer (calculations.py), including the fallback path
where Cm/Cwp are estimated from Cb when not supplied.
"""

import pytest

from app.modules.hydrostatics import formulas
from app.modules.hydrostatics.calculations import calculate_hydrostatics
from app.api.schemas.vessel_input import VesselInput


# ==========================================================
# formulas.py — pure function tests
# ==========================================================

def test_displacement_volume():
    volume = formulas.displacement_volume(lwl=10.0, beam=3.0, draft=1.0, cb=0.45)
    assert volume == pytest.approx(13.5)


def test_displacement_mass():
    mass = formulas.displacement_mass(volume_m3=13.5, water_density_kg_m3=1025.0)
    assert mass == pytest.approx(13837.5)


def test_waterplane_area():
    awp = formulas.waterplane_area(lwl=10.0, beam=3.0, cwp=0.75)
    assert awp == pytest.approx(22.5)


def test_midship_area():
    am = formulas.midship_area(beam=3.0, draft=1.0, cm=0.7)
    assert am == pytest.approx(2.1)


def test_estimate_cwp_from_cb_is_higher_than_cb():
    # Waterplane coefficient is conventionally fuller than block coefficient.
    cb = 0.45
    cwp = formulas.estimate_cwp_from_cb(cb)
    assert cwp > cb


def test_estimate_cm_from_cb_is_higher_than_cb():
    cb = 0.45
    cm = formulas.estimate_cm_from_cb(cb)
    assert cm > cb


def test_estimate_kb_within_draft():
    # KB must physically be less than the draft.
    kb = formulas.estimate_kb(draft=1.0, cb=0.45, cwp=0.75)
    assert 0 < kb < 1.0


def test_estimate_bmt_is_positive_for_valid_inputs():
    it = formulas.transverse_moment_of_inertia(lwl=10.0, beam=3.0, cwp=0.75)
    bmt = formulas.estimate_bmt(it, volume_m3=13.5)
    assert bmt > 0


def test_lcb_percent_increases_with_cp():
    lower = formulas.estimate_lcb_percent(cp=0.55)
    higher = formulas.estimate_lcb_percent(cp=0.75)
    assert higher > lower


# ==========================================================
# calculations.py — orchestration tests
# ==========================================================

def _build_vessel_input(**overrides) -> VesselInput:
    defaults = dict(
        lwl=10.0,
        beam=3.0,
        draft=1.0,
        depth=1.6,
        cb=0.45,
        cp=None,
        cm=None,
        cwp=None,
        displacement=13800.0,
        design_speed=18.0,
        deadrise=15.0,
        vessel_type="survey",
    )
    defaults.update(overrides)
    return VesselInput(**defaults)


def test_calculate_hydrostatics_with_full_coefficients():
    vessel_input = _build_vessel_input(cp=0.62, cm=0.72, cwp=0.78)
    result = calculate_hydrostatics(vessel_input)

    assert result.displacement > 0
    assert result.displacement_volume == pytest.approx(10.0 * 3.0 * 1.0 * 0.45)
    assert result.waterplane_area == pytest.approx(10.0 * 3.0 * 0.78)
    assert result.midship_area == pytest.approx(3.0 * 1.0 * 0.72)
    assert result.bmt > 0
    assert 0 < result.kb < vessel_input.draft


def test_calculate_hydrostatics_estimates_missing_coefficients():
    # Cp, Cm, Cwp all omitted — should fall back to Cb-based estimation
    # instead of raising an error.
    vessel_input = _build_vessel_input(cp=None, cm=None, cwp=None)
    result = calculate_hydrostatics(vessel_input)

    assert result.displacement > 0
    assert result.bmt > 0


def test_calculate_hydrostatics_with_near_minimum_dimensions():
    # Scaled-down but proportionally reasonable dimensions (same
    # length-to-beam ratio as the default fixture) — confirms the
    # volume guard does not falsely reject small but valid input.
    vessel_input = _build_vessel_input(lwl=1.0, beam=0.3, draft=0.1, depth=0.16, cb=0.45)
    result = calculate_hydrostatics(vessel_input)
    assert result.displacement_volume > 0