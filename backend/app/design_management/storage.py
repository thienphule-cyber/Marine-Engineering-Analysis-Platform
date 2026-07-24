import json
import threading
from pathlib import Path
from typing import Any, Dict, Optional

class JsonFileStore:
    def __init__(self, file_path: str):
        self._path = Path(file_path)
        self._lock = threading.Lock()
        self._data: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            with self._path.open("r", encoding="utf-8") as f:
                self._data = json.load(f)
        else:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._data = {}
            self._flush()

    def _flush(self) -> None:
        with self._path.open("w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, default=str)

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            return self._data.get(key)

    def list(self) -> list[Any]:
        with self._lock:
            return list(self._data.values())

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._data[key] = value
            self._flush()

    def delete(self, key: str) -> bool:
        with self._lock:
            if key not in self._data:
                return False
            del self._data[key]
            self._flush()
            return True