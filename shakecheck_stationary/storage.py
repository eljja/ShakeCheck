"""Privacy-safe local storage for stationary server ingest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

IngestKind = Literal["receipt", "echeck", "calibration"]


FORBIDDEN_PUBLIC_MARKERS = (
    "raw_gps",
    "raw_location",
    "raw_ble",
    "raw_wifi",
    "ble_mac",
    "wifi_mac",
    "mac_address",
    "device_mac",
    "bssid",
    "ssid",
    "imei",
    "social_graph",
    "contact_graph",
)


@dataclass(frozen=True)
class IngestRecord:
    kind: IngestKind
    payload: dict[str, Any]

    def validate(self) -> None:
        if self.kind not in {"receipt", "echeck", "calibration"}:
            raise ValueError("invalid ingest kind")
        if not isinstance(self.payload, dict):
            raise ValueError("payload must be an object")
        _assert_privacy_safe(self.payload)


@dataclass
class StationaryStore:
    root: Path

    def __post_init__(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)

    def append(self, record: IngestRecord) -> dict[str, Any]:
        record.validate()
        path = self._path_for(record.kind)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record.payload, ensure_ascii=False, sort_keys=True))
            handle.write("\n")
        return {"accepted": True, "kind": record.kind, "count": self.count(record.kind)}

    def count(self, kind: IngestKind) -> int:
        path = self._path_for(kind)
        if not path.exists():
            return 0
        with path.open("r", encoding="utf-8") as handle:
            return sum(1 for line in handle if line.strip())

    def counts(self) -> dict[str, int]:
        return {
            "receipt": self.count("receipt"),
            "echeck": self.count("echeck"),
            "calibration": self.count("calibration"),
        }

    def _path_for(self, kind: IngestKind) -> Path:
        return self.root / f"{kind}.jsonl"


def _assert_privacy_safe(value: Any, *, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            _assert_text_safe(str(key), path=f"{path}.{key}")
            _assert_privacy_safe(item, path=f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _assert_privacy_safe(item, path=f"{path}[{index}]")
    elif isinstance(value, str):
        _assert_text_safe(value, path=path)


def _assert_text_safe(value: str, *, path: str) -> None:
    lowered = value.lower()
    for marker in FORBIDDEN_PUBLIC_MARKERS:
        if marker in lowered:
            raise ValueError(f"privacy-unsafe marker {marker!r} at {path}")
