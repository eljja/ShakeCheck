"""Local PC Vault device registry prototype."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from shakecheck_sdk import DeviceBinding


@dataclass(frozen=True)
class RegisteredDevice:
    device_id: str
    binding: DeviceBinding
    status: str
    paired_at_seconds: int
    active_after_seconds: int
    revoked_at_seconds: int | None = None

    @property
    def active(self) -> bool:
        return self.status == "active"


class VaultRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path

    def add_pending(
        self,
        *,
        device_id: str,
        binding: DeviceBinding,
        paired_at_seconds: int,
        active_after_seconds: int,
    ) -> RegisteredDevice:
        devices = self._load()
        if device_id in devices and devices[device_id].status != "revoked":
            raise ValueError("device already registered")
        record = RegisteredDevice(
            device_id=device_id,
            binding=binding,
            status="pending",
            paired_at_seconds=paired_at_seconds,
            active_after_seconds=active_after_seconds,
        )
        devices[device_id] = record
        self._save(devices)
        return record

    def activate_due(self, *, now_seconds: int) -> list[RegisteredDevice]:
        devices = self._load()
        activated: list[RegisteredDevice] = []
        for device_id, record in list(devices.items()):
            if record.status == "pending" and now_seconds >= record.active_after_seconds:
                updated = RegisteredDevice(
                    device_id=record.device_id,
                    binding=record.binding,
                    status="active",
                    paired_at_seconds=record.paired_at_seconds,
                    active_after_seconds=record.active_after_seconds,
                )
                devices[device_id] = updated
                activated.append(updated)
        self._save(devices)
        return activated

    def revoke(self, *, device_id: str, now_seconds: int) -> RegisteredDevice:
        devices = self._load()
        if device_id not in devices:
            raise KeyError("unknown device")
        record = devices[device_id]
        updated = RegisteredDevice(
            device_id=record.device_id,
            binding=DeviceBinding(
                device_label=record.binding.device_label,
                person_cluster_hint=record.binding.person_cluster_hint,
                trust_score=record.binding.trust_score,
                revoked=True,
            ),
            status="revoked",
            paired_at_seconds=record.paired_at_seconds,
            active_after_seconds=record.active_after_seconds,
            revoked_at_seconds=now_seconds,
        )
        devices[device_id] = updated
        self._save(devices)
        return updated

    def list_devices(self) -> list[RegisteredDevice]:
        return sorted(self._load().values(), key=lambda record: record.device_id)

    def _load(self) -> dict[str, RegisteredDevice]:
        if not self.path.exists():
            return {}
        data = json.loads(self.path.read_text(encoding="utf-8"))
        devices: dict[str, RegisteredDevice] = {}
        for item in data.get("devices", []):
            binding = item["binding"]
            devices[item["device_id"]] = RegisteredDevice(
                device_id=item["device_id"],
                binding=DeviceBinding(
                    device_label=binding["device_label"],
                    person_cluster_hint=binding["person_cluster_hint"],
                    trust_score=binding["trust_score"],
                    revoked=binding.get("revoked", False),
                ),
                status=item["status"],
                paired_at_seconds=item["paired_at_seconds"],
                active_after_seconds=item["active_after_seconds"],
                revoked_at_seconds=item.get("revoked_at_seconds"),
            )
        return devices

    def _save(self, devices: dict[str, RegisteredDevice]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "devices": [
                {
                    **asdict(record),
                    "binding": asdict(record.binding),
                }
                for record in sorted(devices.values(), key=lambda item: item.device_id)
            ]
        }
        self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
