"""
Unit tests for the mission performance module.
"""

import pytest

from app.modules.mission_performance.calculations import calculate_mission_performance
from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import ResistancePowerResult


def _build_vessel_input(**overrides) -> VesselInput:
    defaults = dict(
        lwl=10.0,
        beam=3.0,
        draft=1.0,
        depth=1.6,
        cb=0.45,
        displacement=4500.0,
        design_speed=20.0,
        vessel_type="survey",
        fuel_capacity=800.0,
        specific_fuel_consumption=210.0,
        reserve_fuel_fraction=0.10,
    )
    defaults.update(overrides)
    return VesselInput(**defaults)


def _build_resistance_power_result(brake_power: float = 150.0) -> ResistancePowerResult:
    return ResistancePowerResult(
        method="savitsky",
        resistance=5000.0,
        effective_power=90.0,
        brake_power=brake_power,
        trim_angle=4.0,
        curve=[],
    )


def test_calculate_mission_performance_returns_available_result():
    vessel_input = _build_vessel_input()
    resistance_power = _build_resistance_power_result(brake_power=150.0)

    result = calculate_mission_performance(vessel_input, resistance_power)

    assert result.available is True
    assert result.fuel_consumption_rate == pytest.approx(210.0 * 150.0 / 1000.0)
    assert result.usable_fuel == pytest.approx(800.0 * 0.9)
    assert result.endurance > 0
    assert result.range == pytest.approx(result.endurance * vessel_input.design_speed)


def test_calculate_mission_performance_unavailable_without_fuel_data():
    vessel_input = _build_vessel_input(fuel_capacity=None, specific_fuel_consumption=None)
    resistance_power = _build_resistance_power_result()

    result = calculate_mission_performance(vessel_input, resistance_power)

    assert result.available is False
    assert result.range == 0.0
    assert result.endurance == 0.0


def test_calculate_mission_performance_reserve_fraction_reduces_usable_fuel():
    low_reserve = _build_vessel_input(reserve_fuel_fraction=0.05)
    high_reserve = _build_vessel_input(reserve_fuel_fraction=0.30)
    resistance_power = _build_resistance_power_result()

    low_result = calculate_mission_performance(low_reserve, resistance_power)
    high_result = calculate_mission_performance(high_reserve, resistance_power)

    assert low_result.usable_fuel > high_result.usable_fuel
    assert low_result.range > high_result.range