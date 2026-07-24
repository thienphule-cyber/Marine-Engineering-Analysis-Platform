from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import MissionPerformanceResult, ResistancePowerResult


def calculate_mission_performance(
    vessel_input: VesselInput, resistance_power: ResistancePowerResult
) -> MissionPerformanceResult:
    """
    Estimate range and endurance at the design speed.

    Returns a result with available=False (and zeroed fields) if fuel
    capacity or specific fuel consumption were not supplied in the
    vessel input — this is treated as an optional analysis, not a
    required one, since not every preliminary design pass has engine
    selection data yet.
    """
    if vessel_input.fuel_capacity is None or vessel_input.specific_fuel_consumption is None:
        return MissionPerformanceResult(
            fuel_consumption_rate=0.0,
            usable_fuel=0.0,
            endurance=0.0,
            range=0.0,
            available=False,
        )

    fuel_consumption_rate = (
        vessel_input.specific_fuel_consumption * resistance_power.brake_power / 1000.0
    )
    usable_fuel = vessel_input.fuel_capacity * (1 - vessel_input.reserve_fuel_fraction)

    if fuel_consumption_rate <= 0:
        raise ValueError("Calculated fuel consumption rate must be positive.")

    endurance_hours = usable_fuel / fuel_consumption_rate
    range_nm = endurance_hours * vessel_input.design_speed

    return MissionPerformanceResult(
        fuel_consumption_rate=fuel_consumption_rate,
        usable_fuel=usable_fuel,
        endurance=endurance_hours,
        range=range_nm,
        available=True,
    )