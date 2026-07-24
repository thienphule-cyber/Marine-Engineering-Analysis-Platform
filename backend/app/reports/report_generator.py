import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from jinja2 import Environment, FileSystemLoader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from docx import Document
from docx.shared import Pt

from app.api.schemas.analysis_output import DesignRecord, ReportResponse, ReportStatus, ReportHistoryEntry
from app.core.config import get_settings
from app.design_management.storage import JsonFileStore
from app.design_management.comparison import build_comparison

ReportFormat = Literal["pdf", "docx"]

_TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
_jinja_env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)))

_settings = get_settings()
_INDEX_PATH = Path(_settings.report_output_dir) / "reports_index.json"
_index_store = JsonFileStore(str(_INDEX_PATH))

# ==========================================================
# Section builders — assemble (label, value) rows per module
# ==========================================================

def _hydrostatics_rows(design: DesignRecord) -> list[tuple[str, str]]:
    h = design.results.hydrostatics
    return [
        ("Displacement", f"{h.displacement:.0f} kg"),
        ("Displacement Volume", f"{h.displacement_volume:.2f} m3"),
        ("Waterplane Area", f"{h.waterplane_area:.2f} m2"),
        ("Midship Area", f"{h.midship_area:.2f} m2"),
        ("LCB", f"{h.lcb:.2f} %LWL"),
        ("LCF", f"{h.lcf:.2f} %LWL"),
        ("KB", f"{h.kb:.3f} m"),
        ("BMt", f"{h.bmt:.3f} m"),
    ]


def _stability_rows(design: DesignRecord) -> list[tuple[str, str]]:
    s = design.results.stability
    avs = f"{s.angle_of_vanishing_stability:.1f} deg" if s.angle_of_vanishing_stability is not None else "beyond curve range"
    return [
        ("GM", f"{s.gm:.3f} m"),
        ("GZmax", f"{s.gz_max:.3f} m"),
        ("Angle at GZmax", f"{s.gz_max_angle:.1f} deg"),
        ("Angle of Vanishing Stability", avs),
    ]


def _resistance_power_rows(design: DesignRecord) -> list[tuple[str, str]]:
    r = design.results.resistance_power
    trim = f"{r.trim_angle:.2f} deg" if r.trim_angle is not None else "n/a (displacement method)"
    return [
        ("Method", r.method),
        ("Resistance (design speed)", f"{r.resistance:.0f} N"),
        ("Effective Power", f"{r.effective_power:.1f} kW"),
        ("Brake Power", f"{r.brake_power:.1f} kW"),
        ("Trim Angle", trim),
    ]


def _weight_estimation_rows(design: DesignRecord) -> list[tuple[str, str]]:
    w = design.results.weight_estimation
    return [
        ("Structure", f"{w.breakdown.structure:.0f} kg"),
        ("Outfit & Furnishing", f"{w.breakdown.outfit:.0f} kg"),
        ("Machinery", f"{w.breakdown.machinery:.0f} kg"),
        ("Electrical", f"{w.breakdown.electrical:.0f} kg"),
        ("Margin", f"{w.breakdown.margin:.0f} kg"),
        ("Lightship Weight (total)", f"{w.lightship_weight:.0f} kg"),
        ("Target Displacement", f"{w.target_displacement:.0f} kg"),
        ("Deadweight Estimate", f"{w.deadweight_estimate:.0f} kg"),
        ("Consistency Flag", "REVIEW" if w.consistency_flag else "OK"),
    ]


def _mission_performance_rows(design: DesignRecord) -> list[tuple[str, str]]:
    m = design.results.mission_performance
    if not m.available:
        return [("Range / Endurance", "Not available — fuel capacity or SFC not supplied")]
    return [
        ("Fuel Consumption Rate", f"{m.fuel_consumption_rate:.2f} kg/hr"),
        ("Usable Fuel", f"{m.usable_fuel:.0f} kg"),
        ("Endurance", f"{m.endurance:.1f} hr"),
        ("Range", f"{m.range:.0f} nm"),
    ]


def _all_sections(design: DesignRecord) -> list[tuple[str, list[tuple[str, str]]]]:
    return [
        ("Hydrostatics", _hydrostatics_rows(design)),
        ("Stability", _stability_rows(design)),
        ("Resistance & Power", _resistance_power_rows(design)),
        ("Weight Estimation", _weight_estimation_rows(design)),
        ("Mission Performance", _mission_performance_rows(design)),
    ]


def _summary_sections(design: DesignRecord) -> list[tuple[str, list[tuple[str, str]]]]:
    """A condensed subset of rows for the Engineering Summary and Design Sheet."""
    h = design.results.hydrostatics
    s = design.results.stability
    r = design.results.resistance_power
    w = design.results.weight_estimation
    return [
        (
            "Key Results",
            [
                ("Displacement", f"{h.displacement:.0f} kg"),
                ("GM", f"{s.gm:.3f} m"),
                ("Brake Power", f"{r.brake_power:.1f} kW"),
                ("Lightship Weight", f"{w.lightship_weight:.0f} kg"),
            ],
        )
    ]

# ==========================================================
# Format builders
# ==========================================================

def _pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportBody", parent=styles["BodyText"], spaceAfter=10, leading=14
        )
    )
    return styles


def _build_pdf(title: str, intro_markdown: str, sections: list[tuple[str, list[tuple[str, str]]]], output_path: Path) -> None:
    styles = _pdf_styles()
    doc = SimpleDocTemplate(str(output_path), pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    story = [Paragraph(title, styles["Title"]), Spacer(1, 0.4 * cm)]

    for line in intro_markdown.strip().splitlines():
        clean = line.lstrip("#").strip()
        if clean:
            story.append(Paragraph(clean, styles["ReportBody"]))
    story.append(Spacer(1, 0.5 * cm))

    for section_title, rows in sections:
        story.append(Paragraph(section_title, styles["Heading2"]))
        table = Table([[label, value] for label, value in rows], colWidths=[8 * cm, 8 * cm])
        table.setStyle(
            TableStyle(
                [
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9CFC7")),
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF1EC")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 0.4 * cm))

    doc.build(story)


def _build_docx(title: str, intro_markdown: str, sections: list[tuple[str, list[tuple[str, str]]]], output_path: Path) -> None:
    doc = Document()
    doc.add_heading(title, level=0)

    for line in intro_markdown.strip().splitlines():
        clean = line.lstrip("#").strip()
        if clean:
            p = doc.add_paragraph(clean)
            p.style.font.size = Pt(10)

    for section_title, rows in sections:
        doc.add_heading(section_title, level=2)
        table = doc.add_table(rows=0, cols=2)
        table.style = "Light Grid Accent 1"
        for label, value in rows:
            row_cells = table.add_row().cells
            row_cells[0].text = label
            row_cells[1].text = value
        doc.add_paragraph()

    doc.save(str(output_path))


def _render_intro(template_name: str, design: DesignRecord) -> str:
    template = _jinja_env.get_template(template_name)
    return template.render(design=design)

# ==========================================================
# Public generation functions
# ==========================================================

def _ensure_output_dir() -> Path:
    output_dir = Path(_settings.report_output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def _register_report(design_id: str, report_type: str, fmt: ReportFormat, file_path: Path) -> ReportResponse:
    report_id = str(uuid.uuid4())
    download_url = f"/reports/files/{file_path.name}"

    _index_store.set(
        report_id,
        {
            "reportId": report_id,
            "designId": design_id,
            "type": report_type,
            "format": fmt,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "downloadUrl": download_url,
        },
    )
    return ReportResponse(report_id=report_id, download_url=download_url)


def generate_technical_report(design: DesignRecord, fmt: ReportFormat = "pdf") -> ReportResponse:
    """Generate a full technical report covering all five calculation modules."""
    output_dir = _ensure_output_dir()
    intro = _render_intro("technical_report_template.md", design)
    sections = _all_sections(design)

    file_name = f"technical_report_{design.id}_{uuid.uuid4().hex[:8]}.{fmt}"
    output_path = output_dir / file_name

    if fmt == "pdf":
        _build_pdf(f"Technical Report — {design.name}", intro, sections, output_path)
    else:
        _build_docx(f"Technical Report — {design.name}", intro, sections, output_path)

    return _register_report(design.id, "Technical Report", fmt, output_path)


def generate_engineering_summary(design: DesignRecord, fmt: ReportFormat = "pdf") -> ReportResponse:
    """Generate a condensed engineering summary (key results only)."""
    output_dir = _ensure_output_dir()
    intro = _render_intro("technical_report_template.md", design)
    sections = _summary_sections(design)

    file_name = f"engineering_summary_{design.id}_{uuid.uuid4().hex[:8]}.{fmt}"
    output_path = output_dir / file_name

    if fmt == "pdf":
        _build_pdf(f"Engineering Summary — {design.name}", intro, sections, output_path)
    else:
        _build_docx(f"Engineering Summary — {design.name}", intro, sections, output_path)

    return _register_report(design.id, "Engineering Summary", fmt, output_path)


def generate_design_sheet(design: DesignRecord, fmt: ReportFormat = "pdf") -> ReportResponse:
    """Generate a single-page design sheet (condensed key results)."""
    output_dir = _ensure_output_dir()
    intro = _render_intro("design_sheet_template.md", design)
    sections = _summary_sections(design)

    file_name = f"design_sheet_{design.id}_{uuid.uuid4().hex[:8]}.{fmt}"
    output_path = output_dir / file_name

    if fmt == "pdf":
        _build_pdf(f"Design Sheet — {design.name}", intro, sections, output_path)
    else:
        _build_docx(f"Design Sheet — {design.name}", intro, sections, output_path)

    return _register_report(design.id, "Design Sheet", fmt, output_path)


def generate_comparison_report(designs: list[DesignRecord], baseline_id: str, fmt: ReportFormat = "pdf") -> ReportResponse:
    """Generate a report comparing multiple designs, using the same grouped rows as the Comparison page."""
    output_dir = _ensure_output_dir()
    comparison = build_comparison(designs, baseline_id)

    sections: list[tuple[str, list[tuple[str, str]]]] = []
    design_names = {d.id: d.name for d in designs}

    for group in comparison.row_groups:
        rows: list[tuple[str, str]] = []
        for row in group.rows:
            values_str = " | ".join(
                f"{design_names.get(design_id, design_id)}: {value:.2f}"
                for design_id, value in row.values.items()
            )
            rows.append((f"{row.label} [{row.unit}]", values_str))
        sections.append((group.group, rows))

    intro = f"Comparison report covering {len(designs)} designs, baseline: {design_names.get(baseline_id, baseline_id)}."
    file_name = f"comparison_report_{uuid.uuid4().hex[:8]}.{fmt}"
    output_path = output_dir / file_name

    if fmt == "pdf":
        _build_pdf("Design Comparison Report", intro, sections, output_path)
    else:
        _build_docx("Design Comparison Report", intro, sections, output_path)

    # Comparison reports aren't tied to a single design id; use "comparison" as a marker.
    return _register_report("comparison", "Comparison Report", fmt, output_path)

# ==========================================================
# Status & history lookups
# ==========================================================

def get_report_status(report_id: str) -> ReportStatus | None:
    entry = _index_store.get(report_id)
    if entry is None:
        return None
    return ReportStatus(status="ready", download_url=entry["downloadUrl"])


def list_reports_for_design(design_id: str) -> list[ReportHistoryEntry]:
    """List all previously generated reports for a given design id, most recent first."""
    entries = [entry for entry in _index_store.list() if entry.get("designId") == design_id]
    entries.sort(key=lambda e: e["createdAt"], reverse=True)
    return [
        ReportHistoryEntry(
            report_id=e["reportId"],
            type=e["type"],
            created_at=e["createdAt"],
            download_url=e["downloadUrl"],
        )
        for e in entries
    ]