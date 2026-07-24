"""
Weight Estimation routes (Module 1.D).

Exposes parametric lightship weight estimation by weight group.
"""

from fastapi import APIRouter, HTTPException

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import WeightEstimationResult
from app.modules.weight_estimation.calculations import calculate_weight_estimation

router = APIRouter(prefix="/weight", tags=["Weight Estimation"])


@router.post("/calculate", response_model=WeightEstimationResult)
def calculate_weight_estimation_endpoint(vessel_input: VesselInput) -> WeightEstimationResult:
    """
    Estimate lightship weight (structure, outfit, machinery, electrical,
    margin) from parametric vessel input, and check consistency against
    target displacement.
    """
    try:
        return calculate_weight_estimation(vessel_input)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc