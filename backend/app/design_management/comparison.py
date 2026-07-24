from app.api.schemas.analysis_output import (
    DesignRecord,
    DesignCompareResult,
    ComparisonRowGroup,
    ComparisonRow,
)

def _row(label: str, unit: str, designs: list[DesignRecord], value_fn) -> ComparisonRow:
    """Build a single comparison row by applying value_fn to each design's results."""
    values = {design.id: value_fn(design) for design in designs}
    return ComparisonRow(label=label, unit=unit, values=values)

def build_comparison(designs: list[DesignRecord], baseline_id: str) -> DesignCompareResult:
    row_groups = [
        ComparisonRowGroup(
            group="Hydrostatics",
            rows=[
                _row("Displacement", "kg", designs, lambda d: d.results.hydrostatics.displacement),
                _row("LCB", "%LWL", designs, lambda d: d.results.hydrostatics.lcb),
                _row("KB", "m", designs, lambda d: d.results.hydrostatics.kb),
                _row("BMt", "m", designs, lambda d: d.results.hydrostatics.bmt),
            ],
        ),
        ComparisonRowGroup(
            group="Stability",
            rows=[
                _row("GM", "m", designs, lambda d: d.results.stability.gm),
                _row("GZmax", "m", designs, lambda d: d.results.stability.gz_max),
                _row("Angle at GZmax", "deg", designs, lambda d: d.results.stability.gz_max_angle),
            ],
        ),
        ComparisonRowGroup(
            group="Resistance & Power",
            rows=[
                _row("Resistance", "N", designs, lambda d: d.results.resistance_power.resistance),
                _row("Brake Power", "kW", designs, lambda d: d.results.resistance_power.brake_power),
            ],
        ),
        ComparisonRowGroup(
            group="Weight Estimation",
            rows=[
                _row("Lightship Weight", "kg", designs, lambda d: d.results.weight_estimation.lightship_weight),
                _row("Margin", "kg", designs, lambda d: d.results.weight_estimation.margin),
                _row(
                    "Deadweight Estimate", "kg", designs,
                    lambda d: d.results.weight_estimation.deadweight_estimate,
                ),
            ],
        ),
        ComparisonRowGroup(
            group="Mission Performance",
            rows=[
                _row(
                    "Range", "nm", designs,
                    lambda d: d.results.mission_performance.range if d.results.mission_performance.available else 0.0,
                ),
                _row(
                    "Endurance", "hr", designs,
                    lambda d: d.results.mission_performance.endurance if d.results.mission_performance.available else 0.0,
                ),
            ],
        ),
    ]

    return DesignCompareResult(row_groups=row_groups)