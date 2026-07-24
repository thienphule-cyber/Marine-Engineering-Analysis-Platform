"""
Stability — GZ curve analysis.

Builds on the point-wise wall-sided GZ formula in formulas.py to
generate a full righting arm curve and derive standard curve metrics:
maximum GZ, angle of vanishing stability (AVS), and area under the
curve over specified angle ranges.

REGULATORY CAVEAT: evaluate_basic_criteria() compares curve metrics
against commonly cited IMO Intact Stability (IS) Code 2008 reference
values (Part A, Reg. 2.2). This is a preliminary screening indicator
only — NOT a substitute for a full regulatory stability assessment,
which depends on the vessel's specific category, the applicable code
(e.g. IMO IS Code for larger vessels, ISO 12217 for small craft),
actual loading conditions, and downflooding angle, none of which are
captured by this platform's parametric input.
"""

from typing import Optional

import numpy as np

from app.modules.stability.formulas import wall_sided_gz


def generate_gz_curve(
    gm: float, bmt: float, max_angle_deg: float, step_deg: float
) -> list[tuple[float, float]]:
    """
    Generate a list of (heel_angle_deg, gz) points from 0 to max_angle_deg,
    evaluating the wall-sided GZ formula at each step.
    """
    points = []
    angle = 0.0
    while angle <= max_angle_deg + 1e-9:
        points.append((angle, wall_sided_gz(gm, bmt, angle)))
        angle += step_deg
    return points


def find_gz_max(points: list[tuple[float, float]]) -> tuple[float, float]:
    """
    Find the (angle, gz) pair with the maximum GZ value from a curve.

    Returns (gz_max_angle, gz_max).
    """
    if not points:
        raise ValueError("GZ curve must contain at least one point.")
    max_point = max(points, key=lambda p: p[1])
    return max_point[0], max_point[1]


def find_angle_of_vanishing_stability(points: list[tuple[float, float]]) -> Optional[float]:
    """
    Find the angle of vanishing stability (AVS): the heel angle beyond
    GZ-max where the righting arm returns to zero, found by linear
    interpolation between the last positive point and the first
    non-positive point that follows it.

    Returns None if GZ stays positive across the entire generated curve
    range — the true AVS then lies beyond max_angle_deg, and should be
    reported by the caller as "greater than the curve's max angle"
    rather than a specific value.
    """
    for i in range(1, len(points)):
        prev_angle, prev_gz = points[i - 1]
        curr_angle, curr_gz = points[i]
        if prev_gz > 0 and curr_gz <= 0:
            fraction = prev_gz / (prev_gz - curr_gz)
            return prev_angle + fraction * (curr_angle - prev_angle)
    return None


def calculate_area_under_curve(
    points: list[tuple[float, float]], angle_start_deg: float, angle_end_deg: float
) -> float:
    if angle_end_deg <= angle_start_deg:
        raise ValueError("angle_end_deg must be greater than angle_start_deg.")

    angles = np.array([p[0] for p in points])
    gz_values = np.array([p[1] for p in points])

    clipped_start = max(angle_start_deg, float(angles[0]))
    clipped_end = min(angle_end_deg, float(angles[-1]))
    if clipped_end <= clipped_start:
        return 0.0

    num_samples = max(int((clipped_end - clipped_start) * 4), 2)
    eval_angles_deg = np.linspace(clipped_start, clipped_end, num=num_samples)
    eval_gz = np.interp(eval_angles_deg, angles, gz_values)
    eval_angles_rad = np.radians(eval_angles_deg)

    return float(np.trapz(eval_gz, eval_angles_rad))


def evaluate_basic_criteria(points: list[tuple[float, float]], gm: float) -> dict:
    gz_max_angle, _ = find_gz_max(points)
    angles = [p[0] for p in points]
    gz_only = [p[1] for p in points]

    curve_max_angle = angles[-1]

    gz_at_30 = float(np.interp(30.0, angles, gz_only)) if curve_max_angle >= 30.0 else None
    area_0_30 = calculate_area_under_curve(points, 0.0, 30.0) if curve_max_angle >= 30.0 else None
    area_0_40 = calculate_area_under_curve(points, 0.0, 40.0) if curve_max_angle >= 40.0 else None

    return {
        "gm_pass": gm >= 0.15,
        "gz_at_30": gz_at_30,
        "gz_at_30_pass": gz_at_30 is not None and gz_at_30 >= 0.20,
        "gz_max_angle_pass": gz_max_angle >= 25.0,
        "area_0_30": area_0_30,
        "area_0_30_pass": area_0_30 is not None and area_0_30 >= 0.055,
        "area_0_40": area_0_40,
        "area_0_40_pass": area_0_40 is not None and area_0_40 >= 0.090,
    }