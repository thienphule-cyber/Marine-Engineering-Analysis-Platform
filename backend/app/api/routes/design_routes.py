"""
Design Management routes (Module 3) + combined analysis pipeline.

Handles:
- Running the full analysis pipeline (all four calculation modules
  at once) for a given vessel input.
- Vessel type presets and case study reference vessels (Module 5).
- CRUD for saved designs.
- Multi-design comparison, structured for the frontend's
  design-comparison-table.js component.
- Report history lookup for a saved design (called by
  report-service.js's listReportsForDesign()).
"""

from fastapi import APIRouter, HTTPException

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import (
    FullAnalysisResult,
    DesignPreset,
    DesignRecord,
    DesignCreateRequest,
    DesignUpdateRequest,
    DesignCompareRequest,
    DesignCompareResult,
    ReportHistoryEntry,
)
from app.design_management.design_manager import get_design_manager, run_full_analysis
from app.design_management.comparison import build_comparison
from app.reports.report_generator import list_reports_for_design

router = APIRouter(prefix="/design", tags=["Design Management"])

_design_manager = get_design_manager()


@router.post("/analyze", response_model=FullAnalysisResult)
def analyze_vessel(vessel_input: VesselInput) -> FullAnalysisResult:
    """
    Run the full engineering analysis pipeline (hydrostatics, stability,
    resistance & power, weight estimation, mission performance) for a
    given vessel input in a single call — used by the Analysis page to
    populate all charts at once.
    """
    try:
        return run_full_analysis(vessel_input)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/presets", response_model=list[DesignPreset])
def get_presets() -> list[DesignPreset]:
    """Return the available vessel type presets with default parametric values."""
    return _design_manager.list_presets()


@router.get("/case-studies", response_model=list[DesignRecord])
def get_case_studies() -> list[DesignRecord]:
    """Return the reference case study vessels (Module 5)."""
    return _design_manager.list_case_studies()


@router.get("/case-studies/{case_study_id}", response_model=DesignRecord)
def get_case_study(case_study_id: str) -> DesignRecord:
    """Return a single case study vessel by id, including computed results."""
    case_study = _design_manager.get_case_study(case_study_id)
    if case_study is None:
        raise HTTPException(status_code=404, detail="Case study not found.")
    return case_study


@router.get("", response_model=list[DesignRecord])
def list_designs() -> list[DesignRecord]:
    """List all saved designs."""
    return _design_manager.list_designs()


@router.get("/{design_id}", response_model=DesignRecord)
def get_design(design_id: str) -> DesignRecord:
    """Fetch a single saved design by id."""
    design = _design_manager.get_design(design_id)
    if design is None:
        raise HTTPException(status_code=404, detail="Design not found.")
    return design


@router.post("", response_model=DesignRecord, status_code=201)
def save_design(payload: DesignCreateRequest) -> DesignRecord:
    """Save a new design (vessel input + computed results)."""
    return _design_manager.create_design(payload)


@router.put("/{design_id}", response_model=DesignRecord)
def update_design(design_id: str, payload: DesignUpdateRequest) -> DesignRecord:
    """Update an existing saved design (name, input, and/or results)."""
    updated = _design_manager.update_design(design_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Design not found.")
    return updated


@router.delete("/{design_id}", status_code=204)
def delete_design(design_id: str) -> None:
    """Delete a saved design."""
    deleted = _design_manager.delete_design(design_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Design not found.")


@router.post("/compare", response_model=DesignCompareResult)
def compare_designs(payload: DesignCompareRequest) -> DesignCompareResult:
    """
    Build a grouped comparison table (Hydrostatics / Resistance & Power /
    Weight Estimation rows, one column per design) for the requested
    design ids, relative to the given baseline design.
    """
    designs = [_design_manager.get_design(design_id) for design_id in payload.design_ids]
    missing_ids = [
        design_id for design_id, design in zip(payload.design_ids, designs) if design is None
    ]
    if missing_ids:
        raise HTTPException(
            status_code=404, detail=f"Design(s) not found: {', '.join(missing_ids)}"
        )

    return build_comparison(designs, payload.baseline_id)


@router.get("/{design_id}/reports", response_model=list[ReportHistoryEntry])
def get_design_reports(design_id: str) -> list[ReportHistoryEntry]:
    """List previously generated reports for a saved design."""
    design = _design_manager.get_design(design_id)
    if design is None:
        raise HTTPException(status_code=404, detail="Design not found.")
    return list_reports_for_design(design_id)