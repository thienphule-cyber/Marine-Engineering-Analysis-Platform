"""
Unit tests for the stability module.
"""

import pytest

from app.modules.stability import formulas
from app.modules.stability.calculations import calculate_stability
from app.api.schemas.vessel_input import VesselInput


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
        displacement=13800.0,
        design_speed=18.0,
        deadrise=15.0,
        vessel_type="survey",
    )
    defaults.update(overrides)
    return VesselInput(**defaults)


# ==========================================================
# formulas.py
# ==========================================================

def test_estimate_kg_within_depth():
    kg = formulas.estimate_kg(depth=1.6)
    assert 0 < kg < 1.6


def test_calculate_gm():
    gm = formulas.calculate_gm(kb=0.5, bmt=1.2, kg=0.9)
    assert gm == pytest.approx(0.8)


def test_wall_sided_gz_zero_at_zero_heel():
    gz = formulas.wall_sided_gz(gm=0.8, bmt=1.2, heel_deg=0.0)
    assert gz == pytest.approx(0.0, abs=1e-9)


def test_wall_sided_gz_positive_for_positive_gm():
    gz = formulas.wall_sided_gz(gm=0.8, bmt=1.2, heel_deg=15.0)
    assert gz > 0

# ==========================================================
# calculations.py
# ==========================================================

def test_calculate_stability_with_supplied_kg():
    vessel_input = _build_vessel_input(vertical_center_of_gravity=0.9)
    result = calculate_stability(vessel_input)

    assert isinstance(result.gm, float)
    assert result.gz_max > 0
    assert 0 <= result.gz_max_angle <= 60
    assert len(result.gz_curve) > 0
    assert result.gz_curve[0].angle == 0.0


def test_calculate_stability_estimates_missing_kg():
    vessel_input = _build_vessel_input(vertical_center_of_gravity=None)
    result = calculate_stability(vessel_input)

    assert isinstance(result.gm, float)
    assert len(result.gz_curve) > 0


def test_calculate_stability_gz_curve_starts_at_zero():
    vessel_input = _build_vessel_input()
    result = calculate_stability(vessel_input)
    assert result.gz_curve[0].gz == pytest.approx(0.0, abs=1e-9)