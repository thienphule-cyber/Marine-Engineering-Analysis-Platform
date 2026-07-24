from fastapi import APIRouter, HTTPException

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import StabilityResult
from app.modules.stability.calculations import calculate_stability

router = APIRouter(prefix="/stability", tags=["Stability"])

@router.post("/calculate", response_model=StabilityResult)
def calculate_stability_endpoint(vessel_input: VesselInput) -> StabilityResult:
    """
    Calculate initial stability (GM) and generate an approximate
    GZ curve across a heel angle range, based on parametric vessel input.
    """
    try:
        return calculate_stability(vessel_input)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc