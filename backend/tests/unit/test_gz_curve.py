"""
Unit tests for the GZ curve analysis module.
"""

import pytest

from app.modules.stability import gz_curve


def _sample_curve():
    """A representative synthetic GZ curve that rises, peaks, and vanishes."""
    return gz_curve.generate_gz_curve(gm=0.9, bmt=1.4, max_angle_deg=60.0, step_deg=5.0)


def test_generate_gz_curve_starts_at_zero():
    points = _sample_curve()
    assert points[0] == (0.0, pytest.approx(0.0, abs=1e-9))


def test_find_gz_max_matches_manual_max():
    points = [(0.0, 0.0), (10.0, 0.3), (20.0, 0.5), (30.0, 0.4)]
    angle, gz = gz_curve.find_gz_max(points)
    assert angle == 20.0
    assert gz == 0.5


def test_find_gz_max_raises_on_empty_list():
    with pytest.raises(ValueError):
        gz_curve.find_gz_max([])


def test_find_angle_of_vanishing_stability_interpolates_zero_crossing():
    # GZ goes positive then crosses to negative between 40 and 50 deg.
    points = [(0.0, 0.0), (10.0, 0.3), (20.0, 0.5), (30.0, 0.4), (40.0, 0.1), (50.0, -0.1)]
    avs = gz_curve.find_angle_of_vanishing_stability(points)
    assert avs is not None
    assert 40.0 < avs < 50.0


def test_find_angle_of_vanishing_stability_returns_none_if_always_positive():
    points = [(0.0, 0.0), (10.0, 0.3), (20.0, 0.5), (30.0, 0.4)]
    avs = gz_curve.find_angle_of_vanishing_stability(points)
    assert avs is None


def test_calculate_area_under_curve_positive_for_positive_gz():
    points = [(0.0, 0.0), (10.0, 0.3), (20.0, 0.5), (30.0, 0.4)]
    area = gz_curve.calculate_area_under_curve(points, 0.0, 30.0)
    assert area > 0


def test_calculate_area_under_curve_zero_outside_range():
    points = [(0.0, 0.0), (10.0, 0.3), (20.0, 0.5)]
    area = gz_curve.calculate_area_under_curve(points, 25.0, 30.0)
    assert area == 0.0


def test_calculate_area_under_curve_raises_on_invalid_range():
    points = [(0.0, 0.0), (10.0, 0.3)]
    with pytest.raises(ValueError):
        gz_curve.calculate_area_under_curve(points, 10.0, 5.0)


def test_evaluate_basic_criteria_returns_all_expected_keys():
    points = _sample_curve()
    result = gz_curve.evaluate_basic_criteria(points, gm=0.9)

    expected_keys = {
        "gm_pass", "gz_at_30", "gz_at_30_pass",
        "gz_max_angle_pass", "area_0_30", "area_0_30_pass",
        "area_0_40", "area_0_40_pass",
    }
    assert expected_keys.issubset(result.keys())


def test_evaluate_basic_criteria_gm_pass_reflects_threshold():
    points = _sample_curve()
    passing = gz_curve.evaluate_basic_criteria(points, gm=0.9)
    failing = gz_curve.evaluate_basic_criteria(points, gm=0.05)

    assert passing["gm_pass"] is True
    assert failing["gm_pass"] is False


def test_evaluate_basic_criteria_none_when_curve_too_short():
    # Curve only reaches 20 deg — 30/40 deg criteria cannot be evaluated.
    short_points = gz_curve.generate_gz_curve(gm=0.9, bmt=1.4, max_angle_deg=20.0, step_deg=5.0)
    result = gz_curve.evaluate_basic_criteria(short_points, gm=0.9)

    assert result["gz_at_30"] is None
    assert result["area_0_30"] is None
    assert result["area_0_40"] is None
    assert result["gz_at_30_pass"] is False
    assert result["area_0_30_pass"] is False