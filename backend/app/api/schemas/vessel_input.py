from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

from app.core.constants import (
    MIN_COEFFICIENT_VALUE,
    MAX_COEFFICIENT_VALUE,
    MIN_LENGTH_M,
    MAX_LENGTH_M,
    VesselType,
)

class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

class VesselInput(CamelModel):
    # ---- Principal dimensions (m) ----
    lwl: float = Field(..., gt=0, le=MAX_LENGTH_M, description="Length on waterline (m)")
    beam: float = Field(..., gt=0, description="Beam (m)")
    draft: float = Field(..., gt=0, description="Draft (m)")
    depth: float = Field(..., gt=0, description="Depth (m)")

    # ---- Form coefficients ----
    cb: float = Field(
        ..., ge=MIN_COEFFICIENT_VALUE, le=MAX_COEFFICIENT_VALUE, description="Block coefficient"
    )
    cp: Optional[float] = Field(
        None, ge=MIN_COEFFICIENT_VALUE, le=MAX_COEFFICIENT_VALUE, description="Prismatic coefficient"
    )
    cm: Optional[float] = Field(
        None, ge=MIN_COEFFICIENT_VALUE, le=MAX_COEFFICIENT_VALUE, description="Midship coefficient"
    )
    cwp: Optional[float] = Field(
        None, ge=MIN_COEFFICIENT_VALUE, le=MAX_COEFFICIENT_VALUE, description="Waterplane coefficient"
    )

    # ---- Loading & operation ----
    displacement: float = Field(..., gt=0, description="Displacement (kg)")
    design_speed: float = Field(..., gt=0, description="Design speed (knots)")
    deadrise: Optional[float] = Field(
        None, ge=0, le=30, description="Deadrise angle (degrees), planing/semi-displacement hulls only"
    )
    vessel_type: VesselType = Field(..., description="Vessel type category")

    # ---- Mission / fuel parameters (optional — used by mission_performance module) ----
    fuel_capacity: Optional[float] = Field(
        None, gt=0, description="Usable fuel tank capacity (kg)"
    )
    specific_fuel_consumption: Optional[float] = Field(
        None, gt=0, description="Specific fuel consumption of the main engine (g/kWh)"
    )
    reserve_fuel_fraction: float = Field(
        0.10, ge=0, le=0.5, description="Fraction of fuel capacity held as reserve (not usable for range)"
    )

    # ---- Stability parameters (optional — used by stability module) ----
    vertical_center_of_gravity: Optional[float] = Field(
        None, gt=0, description="Vertical center of gravity above baseline, KG (m). Estimated from Depth if not supplied."
    )

    @field_validator("draft")
    @classmethod
    def draft_must_be_less_than_depth(cls, draft: float, info) -> float:
        """Cross-field check: draft must be less than depth."""
        depth = info.data.get("depth")
        if depth is not None and draft >= depth:
            raise ValueError("draft must be less than depth")
        return draft
    
    @field_validator("beam")
    @classmethod
    def beam_to_length_ratio_reasonable(cls, beam: float, info) -> float:
        """
        Cross-field sanity check: flags an implausible length-to-beam
        ratio, which usually indicates a unit-entry mistake rather than
        a real small-craft design.
        """
        lwl = info.data.get("lwl")
        if lwl is not None and beam > 0:
            ratio = lwl / beam
            if ratio < 1.5 or ratio > 12:
                raise ValueError("length-to-beam ratio is outside a plausible range for small craft")
        return beam