import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.api.schemas.vessel_input import VesselInput
from app.api.schemas.analysis_output import (
    FullAnalysisResult,
    DesignRecord,
    DesignPreset,
    DesignCreateRequest,
    DesignUpdateRequest,
)
from app.design_management.storage import JsonFileStore
from app.modules.hydrostatics.calculations import calculate_hydrostatics
from app.modules.stability.calculations import calculate_stability
from app.modules.resistance_power.calculations import calculate_resistance_power
from app.modules.weight_estimation.calculations import calculate_weight_estimation
from app.modules.mission_performance.calculations import calculate_mission_performance

from functools import lru_cache

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_PRESETS_PATH = _DATA_DIR / "presets" / "vessel_type_presets.json"
_CASE_STUDIES_DIR = _DATA_DIR / "case_studies"
_SAVED_DESIGNS_PATH = _DATA_DIR / "saved_designs.json"

def run_full_analysis(vessel_input: VesselInput) -> FullAnalysisResult:
    hydrostatics = calculate_hydrostatics(vessel_input)
    stability = calculate_stability(vessel_input)
    resistance_power = calculate_resistance_power(vessel_input)
    weight_estimation = calculate_weight_estimation(vessel_input)
    mission_performance = calculate_mission_performance(vessel_input, resistance_power)

    return FullAnalysisResult(
        hydrostatics=hydrostatics,
        stability=stability,
        resistance_power=resistance_power,
        weight_estimation=weight_estimation,
        mission_performance=mission_performance,
    )

class DesignManager:
    def __init__(self):
        self._storage = JsonFileStore(str(_SAVED_DESIGNS_PATH))
        self._case_study_cache: dict[str, DesignRecord] = {}

    # ---- Presets ----

    def list_presets(self) -> list[DesignPreset]:
        """Load vessel type presets from the static JSON file."""
        with _PRESETS_PATH.open("r", encoding="utf-8") as f:
            raw_presets = json.load(f)
        return [DesignPreset(**preset) for preset in raw_presets]

    # ---- Case studies (Module 5) ----

    def list_case_studies(self) -> list[DesignRecord]:
        """Load and compute results for every case study JSON file."""
        case_study_files = sorted(_CASE_STUDIES_DIR.glob("*.json"))
        return [self._load_case_study_file(path) for path in case_study_files]

    def get_case_study(self, case_study_id: str) -> Optional[DesignRecord]:
        """Load and compute results for a single case study by id."""
        if case_study_id in self._case_study_cache:
            return self._case_study_cache[case_study_id]

        for record in self.list_case_studies():
            if record.id == case_study_id:
                return record
        return None

    def _load_case_study_file(self, path: Path) -> DesignRecord:
        with path.open("r", encoding="utf-8") as f:
            raw = json.load(f)

        if raw["id"] in self._case_study_cache:
            return self._case_study_cache[raw["id"]]

        vessel_input = VesselInput(**raw["input"])
        results = run_full_analysis(vessel_input)
        now = datetime.now(timezone.utc).isoformat()

        record = DesignRecord(
            id=raw["id"],
            name=raw["name"],
            description=raw.get("description"),
            input=vessel_input,
            results=results,
            created_at=now,
            updated_at=now,
        )
        self._case_study_cache[raw["id"]] = record
        return record

    # ---- Saved designs (Module 3 CRUD) ----

    def list_designs(self) -> list[DesignRecord]:
        return [DesignRecord(**record) for record in self._storage.list()]

    def get_design(self, design_id: str) -> Optional[DesignRecord]:
        raw = self._storage.get(design_id)
        return DesignRecord(**raw) if raw is not None else None

    def create_design(self, payload: DesignCreateRequest) -> DesignRecord:
        design_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        record = DesignRecord(
            id=design_id,
            name=payload.name,
            description=None,
            input=payload.input,
            results=payload.results,
            created_at=now,
            updated_at=now,
        )
        self._storage.set(design_id, record.model_dump(by_alias=True))
        return record

    def update_design(self, design_id: str, payload: DesignUpdateRequest) -> Optional[DesignRecord]:
        existing = self.get_design(design_id)
        if existing is None:
            return None

        updated = existing.model_copy(
            update={
                "name": payload.name if payload.name is not None else existing.name,
                "input": payload.input if payload.input is not None else existing.input,
                "results": payload.results if payload.results is not None else existing.results,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._storage.set(design_id, updated.model_dump(by_alias=True))
        return updated

    def delete_design(self, design_id: str) -> bool:
        return self._storage.delete(design_id)
    
@lru_cache
def get_design_manager() -> DesignManager:
    """
    Return a process-wide singleton DesignManager instance.

    Every route module must call this instead of instantiating
    DesignManager() directly. A separate instance per module would
    each load the JSON-backed store once at import time and keep its
    own in-memory copy — a design saved through one instance would
    never be visible through another until the server restarts,
    surfacing as a false "design not found" from routes that happen
    to use a different instance than the one that saved it.
    """
    return DesignManager()