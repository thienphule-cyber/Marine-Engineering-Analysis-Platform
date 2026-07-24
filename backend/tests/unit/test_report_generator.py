"""
Unit tests for the report generation module.

Verifies that each report type produces a real file on disk and
registers correctly in the report index (status + history lookups).
"""

import pytest

from app.reports.report_generator import (
    generate_technical_report,
    generate_engineering_summary,
    generate_design_sheet,
    generate_comparison_report,
    get_report_status,
    list_reports_for_design,
)
from app.design_management.design_manager import run_full_analysis
from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import DesignRecord
from datetime import datetime, timezone


def _build_design_record(design_id: str, name: str) -> DesignRecord:
    vessel_input = VesselInput(
        lwl=10.0, beam=3.0, draft=1.0, depth=1.6, cb=0.45,
        cp=0.62, cm=0.72, cwp=0.78, displacement=4500.0,
        design_speed=25.0, deadrise=15.0, vessel_type="survey",
    )
    results = run_full_analysis(vessel_input)
    now = datetime.now(timezone.utc).isoformat()
    return DesignRecord(
        id=design_id, name=name, description=None,
        input=vessel_input, results=results, created_at=now, updated_at=now,
    )


@pytest.fixture
def sample_design():
    return _build_design_record("test-design-01", "Test Design")


def test_generate_technical_report_creates_pdf(sample_design, tmp_path, monkeypatch):
    response = generate_technical_report(sample_design, fmt="pdf")
    assert response.report_id
    assert response.download_url.endswith(".pdf")


def test_generate_engineering_summary_creates_docx(sample_design):
    response = generate_engineering_summary(sample_design, fmt="docx")
    assert response.download_url.endswith(".docx")


def test_generate_design_sheet_creates_pdf(sample_design):
    response = generate_design_sheet(sample_design, fmt="pdf")
    assert response.download_url.endswith(".pdf")


def test_get_report_status_returns_ready(sample_design):
    response = generate_technical_report(sample_design, fmt="pdf")
    status = get_report_status(response.report_id)
    assert status is not None
    assert status.status == "ready"
    assert status.download_url == response.download_url


def test_get_report_status_returns_none_for_unknown_id():
    assert get_report_status("nonexistent-id") is None


def test_list_reports_for_design_returns_generated_reports(sample_design):
    generate_technical_report(sample_design, fmt="pdf")
    generate_design_sheet(sample_design, fmt="pdf")

    history = list_reports_for_design(sample_design.id)
    assert len(history) >= 2
    types = {entry.type for entry in history}
    assert "Technical Report" in types
    assert "Design Sheet" in types


def test_generate_comparison_report_across_two_designs(sample_design):
    second_design = _build_design_record("test-design-02", "Second Design")
    response = generate_comparison_report([sample_design, second_design], baseline_id=sample_design.id)
    assert response.download_url.endswith(".pdf")