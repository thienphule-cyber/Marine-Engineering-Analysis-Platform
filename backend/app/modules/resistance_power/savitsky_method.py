from scipy.optimize import brentq
from app.core.constants import GRAVITY_M_S2, ITTC_1957_CORRELATION_CONSTANT

# Default running trim angle used when not otherwise specified.
# Representative of typical small planing craft at cruise (degrees).
DEFAULT_TRIM_ANGLE_DEG: float = 4.0

def speed_coefficient(speed_m_s: float, beam: float) -> float:
    """
    Speed coefficient.

    Cv = V / sqrt(g * b)
    """
    return speed_m_s / (GRAVITY_M_S2 * beam) ** 0.5


def load_coefficient(displacement_kg: float, water_density: float, beam: float) -> float:
    """
    Load coefficient.

    CDelta = Delta / (rho * g * b^3)
    """
    displacement_n = displacement_kg * GRAVITY_M_S2
    return displacement_n / (water_density * GRAVITY_M_S2 * beam ** 3)


def _cl0_from_clbeta(cl_beta: float, deadrise_deg: float) -> float:
    """
    Invert the deadrise-correction equation to recover CL0 (zero-deadrise
    lift coefficient) from CLbeta (deadrise-corrected lift coefficient):

    CLbeta = CL0 - 0.0065 * beta * CL0^0.60

    Solved numerically since CL0 appears both linearly and raised to a
    fractional power.
    """
    if cl_beta <= 0:
        raise ValueError("Load-derived lift coefficient must be positive.")

    def residual(cl0: float) -> float:
        return cl0 - 0.0065 * deadrise_deg * (cl0 ** 0.60) - cl_beta

    # CL0 >= CLbeta always (deadrise correction only reduces lift), and
    # is bounded well above any physically reasonable value at a
    # generous upper bracket.
    return brentq(residual, cl_beta, cl_beta + 5.0, xtol=1e-8)


def solve_wetted_length_ratio(cl0: float, trim_deg: float, cv: float) -> float:
    """
    Solve for the mean wetted length-to-beam ratio (lambda) from
    Savitsky's basic planing lift equation:

    CL0 = tau^1.1 * (0.012 * lambda^0.5 + 0.0055 * lambda^2.5 / Cv^2)

    Solved numerically for lambda given a fixed trim angle.
    """
    if trim_deg <= 0 or cv <= 0:
        raise ValueError("Trim angle and speed coefficient must be positive.")

    trim_term = trim_deg ** 1.1

    def residual(lam: float) -> float:
        return trim_term * (0.012 * lam ** 0.5 + 0.0055 * lam ** 2.5 / cv ** 2) - cl0

    return brentq(residual, 1e-4, 20.0, xtol=1e-8)


def reynolds_number(speed_m_s: float, wetted_length_m: float, kinematic_viscosity: float) -> float:
    """Reynolds number based on mean wetted length."""
    return speed_m_s * wetted_length_m / kinematic_viscosity


def ittc_friction_coefficient(reynolds_number_value: float) -> float:
    """
    ITTC 1957 model-ship correlation line frictional resistance
    coefficient.

    Cf = 0.075 / (log10(Rn) - 2)^2
    """
    import math

    return ITTC_1957_CORRELATION_CONSTANT / (math.log10(reynolds_number_value) - 2) ** 2


def savitsky_resistance(
    displacement_kg: float,
    trim_deg: float,
    water_density: float,
    speed_m_s: float,
    wetted_length_ratio: float,
    beam: float,
    friction_coefficient: float,
    deadrise_deg: float,
) -> float:
    """
    Total resistance for a planing hull (Savitsky), combining the
    pressure (residuary) component and the frictional component:

    R_T = Delta * tan(tau) + (0.5 * rho * V^2 * lambda * b^2 * Cf) / cos(beta)
    """
    import math

    trim_rad = math.radians(trim_deg)
    deadrise_rad = math.radians(deadrise_deg)
    displacement_n = displacement_kg * GRAVITY_M_S2

    pressure_component = displacement_n * math.tan(trim_rad)
    friction_component = (
        0.5 * water_density * speed_m_s ** 2 * wetted_length_ratio * beam ** 2 * friction_coefficient
    ) / math.cos(deadrise_rad)

    return pressure_component + friction_component