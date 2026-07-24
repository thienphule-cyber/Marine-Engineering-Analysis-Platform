import math

from app.core.constants import STABILITY_KG_FROM_DEPTH_FRACTION


def estimate_kg(depth: float) -> float:
    """
    Estimate the vertical center of gravity (KG) above baseline from
    Depth, when KG is not supplied directly.

    KG ~= f * D   (small-craft empirical approximation)
    """
    return STABILITY_KG_FROM_DEPTH_FRACTION * depth


def calculate_gm(kb: float, bmt: float, kg: float) -> float:
    """
    Initial transverse metacentric height.

    GM = KB + BMt - KG   (m)
    """
    return kb + bmt - kg


def wall_sided_gz(gm: float, bmt: float, heel_deg: float) -> float:
    """
    Righting arm at a given heel angle, using the wall-sided formula.

    GZ = sin(heel) * [GM + 0.5 * BMt * tan^2(heel)]   (m)

    Valid as a preliminary approximation up to moderate heel angles;
    see module docstring for the underlying assumption and its limits.
    """
    heel_rad = math.radians(heel_deg)
    return math.sin(heel_rad) * (gm + 0.5 * bmt * math.tan(heel_rad) ** 2)
