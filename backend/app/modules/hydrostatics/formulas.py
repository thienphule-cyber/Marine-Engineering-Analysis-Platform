from app.core.constants import (
    HYDROSTATICS_CWP_FROM_CB_A,
    HYDROSTATICS_CWP_FROM_CB_B,
    HYDROSTATICS_CM_FROM_CB_A,
    HYDROSTATICS_CM_FROM_CB_B,
    HYDROSTATICS_CIT_DEFAULT,
)

def estimate_cwp_from_cb(cb: float) -> float:
    return HYDROSTATICS_CWP_FROM_CB_A + HYDROSTATICS_CWP_FROM_CB_B * cb

def estimate_cm_from_cb(cb: float) -> float:
    return HYDROSTATICS_CM_FROM_CB_A + HYDROSTATICS_CM_FROM_CB_B * cb

def displacement_volume(lwl: float, beam: float, draft: float, cb: float) -> float:
    return lwl * beam * draft * cb

def displacement_mass(volume_m3: float, water_density_kg_m3: float) -> float:
    return water_density_kg_m3 * volume_m3

def waterplane_area(lwl: float, beam: float, cwp: float) -> float:
    return lwl * beam * cwp

def midship_area(beam: float, draft: float, cm: float) -> float:
    return beam * draft * cm

def estimate_lcb_percent(cp: float) -> float:
    return 10.0 * (cp - 0.65)

def estimate_lcf_percent(cwp: float) -> float:
    return 8.0 * (cwp - 0.70)

def estimate_kb(draft: float, cb: float, cwp: float) -> float:
    return draft * (cb / (cb + cwp))


def transverse_moment_of_inertia(lwl: float, beam: float, cwp: float) -> float:
    cit = HYDROSTATICS_CIT_DEFAULT * (cwp / 0.70)
    return cit * lwl * (beam ** 3)


def estimate_bmt(transverse_inertia_m4: float, volume_m3: float) -> float:
    return transverse_inertia_m4 / volume_m3