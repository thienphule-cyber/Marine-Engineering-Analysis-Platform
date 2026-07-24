"""
Report Generation routes (Module 4).

Handles generation of technical reports, engineering summaries, design
sheets, and comparison reports as downloadable files, plus report
history and status lookup for a given design.
"""

from fastapi import APIRouter, HTTPException

from app.api.schemas.analysis_output import (
    ReportRequest,
    ComparisonReportRequest,
    ReportResponse,
    ReportStatus,
    ReportHistoryEntry,
)
from app.design_management.design_manager import get_design_manager
from app.reports.report_generator import (
    generate_technical_report,
    generate_engineering_summary,
    generate_design_sheet,
    generate_comparison_report,
    get_report_status,
    list_reports_for_design,
)

router = APIRouter(prefix="/reports", tags=["Reports"])

_design_manager = get_design_manager()


def _get_design_or_404(design_id: str):
    design = _design_manager.get_design(design_id)
    if design is None:
        raise HTTPException(status_code=404, detail="Design not found.")
    return design


@router.post("/technical", response_model=ReportResponse)
def create_technical_report(payload: ReportRequest) -> ReportResponse:
    """Generate a full technical report (all modules) for a saved design."""
    design = _get_design_or_404(payload.design_id)
    return generate_technical_report(design, fmt=payload.format)


@router.post("/summary", response_model=ReportResponse)
def create_engineering_summary(payload: ReportRequest) -> ReportResponse:
    """Generate a concise engineering summary for a saved design."""
    design = _get_design_or_404(payload.design_id)
    return generate_engineering_summary(design, fmt=payload.format)


@router.post("/design-sheet", response_model=ReportResponse)
def create_design_sheet(payload: ReportRequest) -> ReportResponse:
    """Generate a single-page design sheet for a saved design."""
    design = _get_design_or_404(payload.design_id)
    return generate_design_sheet(design, fmt=payload.format)


@router.post("/comparison", response_model=ReportResponse)
def create_comparison_report(payload: ComparisonReportRequest) -> ReportResponse:
    """Generate a comparison report covering multiple designs."""
    designs = [_get_design_or_404(design_id) for design_id in payload.design_ids]
    return generate_comparison_report(designs, payload.baseline_id)


@router.get("/{report_id}/status", response_model=ReportStatus)
def report_status(report_id: str) -> ReportStatus:
    """Check the generation status of a report (pending/ready/failed)."""
    status = get_report_status(report_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return status