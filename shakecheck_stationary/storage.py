"""Privacy-safe local storage for stationary server ingest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

IngestKind = Literal["receipt", "echeck", "calibration", "challenge"]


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
        if self.kind not in {"receipt", "echeck", "calibration", "challenge"}:
            raise ValueError("invalid ingest kind")
        if not isinstance(self.payload, dict):
            raise ValueError("payload must be an object")
        _assert_privacy_safe(self.payload)
        _assert_kind_schema(self.kind, self.payload)

    def record_id(self) -> str:
        self.validate()
        if self.kind == "receipt":
            return f"receipt:{self.payload['event_id']}:{self.payload['nullifier']}"
        if self.kind == "echeck":
            return f"echeck:{self.payload['issuer_id']}:{self.payload['serial']}:{self.payload['nullifier']}"
        if self.kind == "challenge":
            return f"challenge:{self.payload['challenge_id']}:{self.payload['nullifier']}"
        return f"calibration:{self.payload['session_id']}"


@dataclass
class StationaryStore:
    root: Path

    def __post_init__(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)

    def append(self, record: IngestRecord) -> dict[str, Any]:
        record.validate()
        record_id = record.record_id()
        if self.has_record_id(record.kind, record_id):
            return {"accepted": True, "duplicate": True, "kind": record.kind, "record_id": record_id, "count": self.count(record.kind)}
        path = self._path_for(record.kind)
        stored = {"record_id": record_id, **record.payload}
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(stored, ensure_ascii=False, sort_keys=True))
            handle.write("\n")
        return {
            "accepted": True,
            "duplicate": False,
            "kind": record.kind,
            "record_id": record_id,
            "count": self.count(record.kind),
        }

    def has_record_id(self, kind: IngestKind, record_id: str) -> bool:
        path = self._path_for(kind)
        if not path.exists():
            return False
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                try:
                    payload = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if payload.get("record_id") == record_id:
                    return True
        return False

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
            "challenge": self.count("challenge"),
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


def _assert_kind_schema(kind: IngestKind, payload: dict[str, Any]) -> None:
    required_by_kind = {
        "receipt": ("event_id", "nullifier"),
        "echeck": ("issuer_id", "serial", "amount", "nullifier"),
        "calibration": ("session_id", "environment_group", "relay_resistance", "verdict"),
        "challenge": ("challenge_id", "nullifier", "round_trip_ms", "accepted", "reason"),
    }
    for field in required_by_kind[kind]:
        if field not in payload:
            raise ValueError(f"{kind} payload missing required field: {field}")
    if kind == "echeck":
        if not isinstance(payload["serial"], int) or payload["serial"] < 0:
            raise ValueError("echeck serial must be a non-negative integer")
        amount = payload["amount"]
        if not isinstance(amount, int | float) or amount <= 0:
            raise ValueError("echeck amount must be positive")
    if kind == "calibration":
        score = payload["relay_resistance"]
        if not isinstance(score, int | float) or not 0.0 <= float(score) <= 1.0:
            raise ValueError("calibration relay_resistance must be between 0 and 1")
        if payload["verdict"] not in {"PHYSICAL_OK", "PHYSICAL_PENDING", "PHYSICAL_REJECT"}:
            raise ValueError("calibration verdict is invalid")
    if kind == "challenge":
        if not isinstance(payload["round_trip_ms"], int | float) or payload["round_trip_ms"] < 0:
            raise ValueError("challenge round_trip_ms must be non-negative")
        if not isinstance(payload["accepted"], bool):
            raise ValueError("challenge accepted must be a boolean")
