"""
Unit tests for the weight estimation module.
"""

import pytest

from app.modules.weight_estimation.calculations import calculate_weight_estimation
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
        displacement=4500.0,
        design_speed=25.0,
        deadrise=15.0,
        vessel_type="survey",
    )
    defaults.update(overrides)
    return VesselInput(**defaults)


def test_calculate_weight_estimation_returns_positive_breakdown():
    vessel_input = _build_vessel_input()
    result = calculate_weight_estimation(vessel_input)

    assert result.breakdown.structure > 0
    assert result.breakdown.outfit > 0
    assert result.breakdown.machinery > 0
    assert result.breakdown.electrical > 0
    assert result.breakdown.margin > 0
    assert result.lightship_weight > 0


def test_calculate_weight_estimation_lightship_equals_sum_of_breakdown():
    vessel_input = _build_vessel_input()
    result = calculate_weight_estimation(vessel_input)

    breakdown_sum = (
        result.breakdown.structure
        + result.breakdown.outfit
        + result.breakdown.machinery
        + result.breakdown.electrical
        + result.breakdown.margin
    )
    assert result.lightship_weight == pytest.approx(breakdown_sum)


def test_calculate_weight_estimation_deadweight_consistency():
    vessel_input = _build_vessel_input()
    result = calculate_weight_estimation(vessel_input)

    assert result.deadweight_estimate == pytest.approx(
        result.target_displacement - result.lightship_weight
    )


def test_calculate_weight_estimation_flags_large_deviation():
    # A very low displacement relative to the vessel's physical size
    # should push the lightship-weight-vs-displacement deviation past
    # the configured tolerance, raising the consistency flag.
    vessel_input = _build_vessel_input(displacement=500.0)
    result = calculate_weight_estimation(vessel_input)

    assert result.consistency_flag is True


def test_calculate_weight_estimation_varies_by_vessel_type():
    survey_input = _build_vessel_input(vessel_type="survey")
    fishing_input = _build_vessel_input(vessel_type="fishing")

    survey_result = calculate_weight_estimation(survey_input)
    fishing_result = calculate_weight_estimation(fishing_input)

    # Different weight coefficients per vessel type should produce
    # different structural weight estimates for identical dimensions.
    assert survey_result.breakdown.structure != fishing_result.breakdown.structure