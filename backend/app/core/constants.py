"""
Engineering constants and empirical coefficients.

Centralizes the numeric constants referenced across the analysis
modules (hydrostatics, stability, resistance/power, weight estimation),
so calibration values live in one place instead of being scattered
across formula implementations.

IMPORTANT: The empirical coefficients below (structural weight
coefficients, machinery specific weight, etc.) are representative
placeholder values consistent with standard small-craft preliminary
design practice, as described in docs/methodology/. They should be
calibrated against the validation cases in docs/validation/ before
being treated as final for a specific vessel category.
"""

from enum import Enum


# ==========================================================
# Physical constants
# ==========================================================

GRAVITY_M_S2: float = 9.81
SEAWATER_DENSITY_KG_M3: float = 1025.0
FRESHWATER_DENSITY_KG_M3: float = 1000.0
SEAWATER_KINEMATIC_VISCOSITY_M2_S: float = 1.19e-6  # at ~15degC
ITTC_1957_CORRELATION_CONSTANT: float = 0.075


# ==========================================================
# Unit systems
# ==========================================================

class UnitSystem(str, Enum):
    METRIC = "metric"
    IMPERIAL = "imperial"


# ==========================================================
# Vessel type / hull regime classification
# ==========================================================

class VesselType(str, Enum):
    SURVEY = "survey"
    FISHING = "fishing"
    ASV = "asv"


class HullRegime(str, Enum):
    DISPLACEMENT = "displacement"
    SEMI_DISPLACEMENT = "semi_displacement"
    PLANING = "planing"


# Froude number thresholds used to auto-select the resistance method
# (see docs/methodology/resistance_power_method.md)
FROUDE_NUMBER_DISPLACEMENT_MAX: float = 0.4
FROUDE_NUMBER_SEMI_DISPLACEMENT_MAX: float = 1.0
# Above FROUDE_NUMBER_SEMI_DISPLACEMENT_MAX: planing regime


# ==========================================================
# Hydrostatics — empirical coefficient estimates
# (used when Cm / Cwp are not supplied directly by the user)
# ==========================================================

# Cwp estimated from Cb: Cwp = a + b * Cb (small-craft approximation)
HYDROSTATICS_CWP_FROM_CB_A: float = 0.444
HYDROSTATICS_CWP_FROM_CB_B: float = 0.520

# Cm estimated from Cb: Cm = a + b * Cb (small-craft approximation)
HYDROSTATICS_CM_FROM_CB_A: float = 0.630
HYDROSTATICS_CM_FROM_CB_B: float = 0.370

# Transverse moment of inertia coefficient (It = Cit * LWL * B^3),
# as a function of Cwp band — coarse lookup, refined in formulas.py
HYDROSTATICS_CIT_DEFAULT: float = 0.0116


# ==========================================================
# Resistance & Power — Savitsky method support constants
# ==========================================================

SAVITSKY_DEADRISE_MIN_DEG: float = 0.0
SAVITSKY_DEADRISE_MAX_DEG: float = 30.0

# Default propulsive coefficient (effective power -> brake power)
# when not supplied by the user, by hull regime.
DEFAULT_PROPULSIVE_COEFFICIENT = {
    HullRegime.PLANING: 0.55,
    HullRegime.SEMI_DISPLACEMENT: 0.60,
    HullRegime.DISPLACEMENT: 0.65,
}

# Simplified resistance allowance margin (appendages, air resistance)
# applied as a percentage addition to calculated resistance.
RESISTANCE_ALLOWANCE_MARGIN: float = 0.08  # 8%


# ==========================================================
# Weight Estimation — parametric coefficients by vessel type
# Ws = Cs * LWL * B * D   (structural weight)
# Wo = Co * LWL           (outfit & furnishing weight)
# Wm = Cm_machinery * PB  (machinery weight, kg per kW)
# We = Ce * (Ws + Wo + Wm) (electrical weight, as fraction)
# ==========================================================

WEIGHT_COEFFICIENTS = {
    VesselType.SURVEY: {
        "cs": 62.0,     # kg/m3 (structural, aluminum construction assumed)
        "co": 180.0,    # kg/m (outfit & furnishing)
        "cm_machinery": 3.8,  # kg/kW (marine diesel, small craft)
        "ce": 0.06,     # electrical as fraction of (Ws+Wo+Wm)
    },
    VesselType.FISHING: {
        "cs": 70.0,
        "co": 150.0,
        "cm_machinery": 4.2,
        "ce": 0.05,
    },
    VesselType.ASV: {
        "cs": 55.0,
        "co": 90.0,
        "cm_machinery": 3.0,
        "ce": 0.08,
    },
}

DEFAULT_WEIGHT_MARGIN_FRACTION: float = 0.08  # 8% design margin


# ==========================================================
# Validation tolerances (see docs/validation/reference_data_comparison.md)
# ==========================================================

VALIDATION_TOLERANCE_PERCENT = {
    "hydrostatics": 5.0,
    "resistance_power": 15.0,
    "weight_estimation": 15.0,
}


# ==========================================================
# General numeric guards
# ==========================================================

MIN_COEFFICIENT_VALUE: float = 0.1
MAX_COEFFICIENT_VALUE: float = 0.999
MIN_LENGTH_M: float = 1.0
MAX_LENGTH_M: float = 60.0  # upper bound for "small vessel" scope of this platform

# ==========================================================
# Stability — empirical KG estimate (used when not supplied)
# ==========================================================

# KG estimated as a fraction of Depth when not supplied directly.
# Representative placeholder for small craft with machinery and
# accommodation at/above the main deck; check against validation cases.
STABILITY_KG_FROM_DEPTH_FRACTION: float = 0.62

# Heel angle range for the generated GZ curve (degrees)
STABILITY_GZ_CURVE_MAX_ANGLE_DEG: float = 60.0
STABILITY_GZ_CURVE_STEP_DEG: float = 5.0