from fastapi import APIRouter, HTTPException

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import ResistancePowerResult
from app.modules.resistance_power.calculations import calculate_resistance_power

router = APIRouter(prefix="/resistance", tags=["Resistance & Power"])

@router.post("/calculate", response_model=ResistancePowerResult)
def calculate_resistance_power_endpoint(vessel_input: VesselInput) -> ResistancePowerResult:
    try:
        return calculate_resistance_power(vessel_input)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc