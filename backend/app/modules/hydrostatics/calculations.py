"""
Hydrostatics — calculation orchestration.

Wraps the formulas in formulas.py: fills in missing form coefficients
(Cm, Cwp) from Cb when not supplied, runs the full set of hydrostatic
calculations, and assembles the result into the API response schema.
"""

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import HydrostaticsResult
from app.core.config import get_settings
from app.modules.hydrostatics import formulas


def calculate_hydrostatics(vessel_input: VesselInput) -> HydrostaticsResult:
    """
    Run the full hydrostatics calculation pipeline for a given
    parametric vessel input.

    Raises:
        ValueError: if the resulting displacement volume is non-positive,
            which would indicate an invalid combination of inputs.
    """
    settings = get_settings()

    cwp = vessel_input.cwp if vessel_input.cwp is not None else formulas.estimate_cwp_from_cb(
        vessel_input.cb
    )
    cm = vessel_input.cm if vessel_input.cm is not None else formulas.estimate_cm_from_cb(
        vessel_input.cb
    )
    cp = vessel_input.cp if vessel_input.cp is not None else vessel_input.cb / cm

    volume = formulas.displacement_volume(
        vessel_input.lwl, vessel_input.beam, vessel_input.draft, vessel_input.cb
    )
    if volume <= 0:
        raise ValueError("Calculated displacement volume must be positive; check input dimensions.")

    displacement = formulas.displacement_mass(volume, settings.default_water_density)
    awp = formulas.waterplane_area(vessel_input.lwl, vessel_input.beam, cwp)
    am = formulas.midship_area(vessel_input.beam, vessel_input.draft, cm)

    lcb = formulas.estimate_lcb_percent(cp)
    lcf = formulas.estimate_lcf_percent(cwp)
    kb = formulas.estimate_kb(vessel_input.draft, vessel_input.cb, cwp)

    it = formulas.transverse_moment_of_inertia(vessel_input.lwl, vessel_input.beam, cwp)
    bmt = formulas.estimate_bmt(it, volume)

    return HydrostaticsResult(
        displacement=displacement,
        displacement_volume=volume,
        waterplane_area=awp,
        midship_area=am,
        lcb=lcb,
        lcf=lcf,
        kb=kb,
        bmt=bmt,
    )