"""
Stability — calculation orchestration.

Computes hydrostatics internally (for KB, BMt), estimates KG if not
supplied, calculates GM, and generates the approximate GZ curve
including its derived metrics (GZmax, angle of vanishing stability).
"""

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import StabilityResult, GZPoint
from app.core.constants import STABILITY_GZ_CURVE_MAX_ANGLE_DEG, STABILITY_GZ_CURVE_STEP_DEG
from app.modules.hydrostatics.calculations import calculate_hydrostatics
from app.modules.stability import formulas
from app.modules.stability import gz_curve


def calculate_stability(vessel_input: VesselInput) -> StabilityResult:
    """
    Run the full stability calculation pipeline for a given parametric
    vessel input.

    Raises:
        ValueError: propagated from calculate_hydrostatics if the
            underlying hydrostatic inputs are invalid.
    """
    hydrostatics = calculate_hydrostatics(vessel_input)

    kg = (
        vessel_input.vertical_center_of_gravity
        if vessel_input.vertical_center_of_gravity is not None
        else formulas.estimate_kg(vessel_input.depth)
    )

    gm = formulas.calculate_gm(hydrostatics.kb, hydrostatics.bmt, kg)

    raw_points = gz_curve.generate_gz_curve(
        gm, hydrostatics.bmt, STABILITY_GZ_CURVE_MAX_ANGLE_DEG, STABILITY_GZ_CURVE_STEP_DEG
    )
    gz_max_angle, gz_max = gz_curve.find_gz_max(raw_points)
    avs = gz_curve.find_angle_of_vanishing_stability(raw_points)

    return StabilityResult(
        gm=gm,
        gz_max=gz_max,
        gz_max_angle=gz_max_angle,
        angle_of_vanishing_stability=avs,
        gz_curve=[GZPoint(angle=angle, gz=gz) for angle, gz in raw_points],
    )