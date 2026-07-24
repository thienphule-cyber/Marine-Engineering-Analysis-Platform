"""
Hydrostatics routes (Module 1.A).

Exposes standalone hydrostatic calculations. Used when the frontend
wants hydrostatics results in isolation, without running the full
analysis pipeline (see design_routes.py for the combined endpoint).
"""

from fastapi import APIRouter, HTTPException

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import HydrostaticsResult
from app.modules.hydrostatics.calculations import calculate_hydrostatics

router = APIRouter(prefix="/hydrostatics", tags=["Hydrostatics"])


@router.post("/calculate", response_model=HydrostaticsResult)
def calculate_hydrostatics_endpoint(vessel_input: VesselInput) -> HydrostaticsResult:
    """
    Calculate hydrostatic properties (displacement, LCB, LCF, KB, BMt,
    waterplane area) from parametric vessel input.
    """
    try:
        return calculate_hydrostatics(vessel_input)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc