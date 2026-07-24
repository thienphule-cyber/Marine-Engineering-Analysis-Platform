from typing import Dict, List, Literal, Optional
from pydantic import Field
from app.api.schemas.vessel_input import CamelModel, VesselInput

# ==========================================================
# Module 1.A — Hydrostatics
# ==========================================================

class HydrostaticsResult(CamelModel):
    """Hydrostatic properties at the design draft."""

    displacement: float = Field(..., description="Displacement (kg)")
    displacement_volume: float = Field(..., description="Displacement volume (m3)")
    waterplane_area: float = Field(..., description="Waterplane area (m2)")
    midship_area: float = Field(..., description="Midship section area (m2)")
    lcb: float = Field(..., description="Longitudinal center of buoyancy (%LWL from midship)")
    lcf: float = Field(..., description="Longitudinal center of flotation (%LWL from midship)")
    kb: float = Field(..., description="Vertical center of buoyancy above baseline (m)")
    bmt: float = Field(..., description="Transverse metacentric radius (m)")


# ==========================================================
# Module 1.B — Stability
# ==========================================================

class GZPoint(CamelModel):
    """A single point on the righting arm (GZ) curve."""

    angle: float = Field(..., description="Heel angle (degrees)")
    gz: float = Field(..., description="Righting arm (m)")


class StabilityResult(CamelModel):
    """Initial stability and righting arm curve results."""

    gm: float = Field(..., description="Initial transverse metacentric height (m)")
    gz_max: float = Field(..., description="Maximum righting arm (m)")
    gz_max_angle: float = Field(..., description="Heel angle at maximum GZ (degrees)")
    gz_curve: List[GZPoint] = Field(..., description="Righting arm curve points")
    angle_of_vanishing_stability: Optional[float] = Field(
        None, description="Heel angle where GZ returns to zero (degrees); None if beyond the generated curve range"
    )


# ==========================================================
# Module 1.C — Resistance & Power
# ==========================================================

class ResistancePowerPoint(CamelModel):
    """A single point on the resistance/power vs speed curve."""

    speed: float = Field(..., description="Speed (knots)")
    resistance: float = Field(..., description="Total resistance (N)")
    power: float = Field(..., description="Brake power (kW)")


class ResistancePowerResult(CamelModel):
    """Resistance and power prediction at design speed, plus curve data."""

    method: Literal["savitsky", "displacement_simplified"] = Field(
        ..., description="Resistance prediction method automatically selected by Froude number"
    )
    resistance: float = Field(..., description="Total resistance at design speed (N)")
    effective_power: float = Field(..., description="Effective power at design speed (kW)")
    brake_power: float = Field(..., description="Estimated brake power at design speed (kW)")
    trim_angle: Optional[float] = Field(None, description="Running trim angle (degrees), planing method only")
    curve: List[ResistancePowerPoint] = Field(..., description="Resistance/power curve across a speed range")


# ==========================================================
# Module 1.D — Weight Estimation
# ==========================================================

class WeightBreakdown(CamelModel):
    """Lightship weight broken down by weight group."""

    structure: float = Field(..., description="Structural weight (kg)")
    outfit: float = Field(..., description="Outfit & furnishing weight (kg)")
    machinery: float = Field(..., description="Machinery weight (kg)")
    electrical: float = Field(..., description="Electrical weight (kg)")
    margin: float = Field(..., description="Design margin allowance (kg)")


class WeightEstimationResult(CamelModel):
    """Lightship weight estimation and consistency check against displacement."""

    lightship_weight: float = Field(..., description="Total estimated lightship weight (kg)")
    margin: float = Field(..., description="Design margin allowance (kg)")
    breakdown: WeightBreakdown
    target_displacement: float = Field(..., description="Displacement supplied as input (kg)")
    deadweight_estimate: float = Field(..., description="Estimated deadweight = target displacement - LWT (kg)")
    consistency_flag: bool = Field(
        ..., description="True if the estimated LWT deviates significantly from target displacement"
    )

# ==========================================================
# Module 1.E — Mission Performance
# ==========================================================

class MissionPerformanceResult(CamelModel):
    """Range and endurance estimate at design speed."""

    fuel_consumption_rate: float = Field(..., description="Fuel consumption rate at design speed (kg/hr)")
    usable_fuel: float = Field(..., description="Usable fuel mass, after reserve deduction (kg)")
    endurance: float = Field(..., description="Endurance at design speed (hours)")
    range: float = Field(..., description="Range at design speed (nautical miles)")
    available: bool = Field(
        ..., description="False if fuel capacity/SFC were not supplied, so this result could not be computed"
    )

# ==========================================================
# Combined full analysis (Module 1, all sub-modules at once)
# ==========================================================

class FullAnalysisResult(CamelModel):
    """Combined result of running all four calculation modules at once."""

    hydrostatics: HydrostaticsResult
    stability: StabilityResult
    resistance_power: ResistancePowerResult
    weight_estimation: WeightEstimationResult
    mission_performance: MissionPerformanceResult


# ==========================================================
# Module 5 — Presets & Case Studies
# ==========================================================

class DesignPreset(CamelModel):
    """A selectable vessel-type preset with default parametric values."""

    id: str
    label: str
    description: Optional[str] = None
    defaults: Dict[str, float | str] = Field(
        default_factory=dict, description="Partial VesselInput field defaults for this preset"
    )


# ==========================================================
# Module 3 — Design Management
# ==========================================================

class DesignRecord(CamelModel):
    """A saved design: input parameters plus computed results."""

    id: str
    name: str
    description: Optional[str] = Field(None, description="Used for case study reference vessels")
    input: VesselInput
    results: FullAnalysisResult
    created_at: str
    updated_at: str


class DesignCreateRequest(CamelModel):
    """Payload to save a new design."""

    name: str
    input: VesselInput
    results: FullAnalysisResult


class DesignUpdateRequest(CamelModel):
    """Payload to update an existing design. All fields optional (partial update)."""

    name: Optional[str] = None
    input: Optional[VesselInput] = None
    results: Optional[FullAnalysisResult] = None


class DesignCompareRequest(CamelModel):
    """Payload requesting a comparison across multiple saved designs."""

    design_ids: List[str] = Field(..., min_length=2, alias="designIds")
    baseline_id: str = Field(..., alias="baselineId")


class ComparisonRow(CamelModel):
    """A single comparison row (one parameter) across all compared designs."""

    label: str
    unit: str
    values: Dict[str, float] = Field(..., description="Keyed by design id")


class ComparisonRowGroup(CamelModel):
    """A group of comparison rows under one analysis category."""

    group: str
    rows: List[ComparisonRow]


class DesignCompareResult(CamelModel):
    """Grouped comparison payload, structured for design-comparison-table.js."""

    row_groups: List[ComparisonRowGroup]


# ==========================================================
# Module 4 — Reports
# ==========================================================

ReportFormat = Literal["pdf", "docx"]


class ReportRequest(CamelModel):
    """Payload requesting generation of a single-design report."""

    design_id: str = Field(..., alias="designId")
    format: ReportFormat = "pdf"


class ComparisonReportRequest(CamelModel):
    """Payload requesting generation of a comparison report."""

    design_ids: List[str] = Field(..., min_length=2, alias="designIds")
    baseline_id: str = Field(..., alias="baselineId")
    format: ReportFormat = "pdf"


class ReportResponse(CamelModel):
    """Response returned immediately after requesting report generation."""

    report_id: str
    download_url: str


class ReportStatus(CamelModel):
    """Status of an (optionally asynchronous) report generation job."""

    status: Literal["pending", "ready", "failed"]
    download_url: Optional[str] = None


class ReportHistoryEntry(CamelModel):
    """A previously generated report, as shown in the report history list."""

    report_id: str
    type: str
    created_at: str
    download_url: str