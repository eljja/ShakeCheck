"""Cross-platform stationary server state and manifest helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from shakecheck_sdk import AppNodeManifest, AppRole, NodeMode, default_manifest
from .storage import StationaryStore

StationaryPlatform = Literal["windows", "linux", "macos"]


ROLE_BY_PLATFORM: dict[str, AppRole] = {
    "windows": AppRole.WINDOWS_STATIONARY,
    "linux": AppRole.LINUX_STATIONARY,
    "macos": AppRole.MACOS_STATIONARY,
}


@dataclass(frozen=True)
class StationaryServerConfig:
    platform: StationaryPlatform
    node_id: str
    listen_host: str = "127.0.0.1"
    listen_port: int = 8765
    storage_dir: str = "reports/stationary-store"
    ingest_token: str | None = None
    rate_limit_per_minute: int = 60
    enable_pc_vault: bool = True
    enable_stationary_witness: bool = True
    enable_settlement_relay: bool = True
    enable_calibration_collector: bool = True

    def validate(self) -> None:
        if self.platform not in ROLE_BY_PLATFORM:
            raise ValueError("platform must be windows, linux, or macos")
        if not self.node_id:
            raise ValueError("node_id is required")
        if not 0 <= self.listen_port < 65536:
            raise ValueError("listen_port is invalid")
        if not self.storage_dir:
            raise ValueError("storage_dir is required")
        if self.ingest_token is not None and len(self.ingest_token) < 12:
            raise ValueError("ingest_token must be at least 12 characters")
        if self.rate_limit_per_minute < 1:
            raise ValueError("rate_limit_per_minute must be positive")


@dataclass
class StationaryServerState:
    config: StationaryServerConfig
    connected_handhelds: int = 0
    pending_receipts: int = 0
    pending_echecks: int = 0
    pending_challenges: int = 0
    calibration_rows: int = 0
    warnings: list[str] = field(default_factory=list)

    def public_status(self) -> dict[str, object]:
        self.config.validate()
        manifest = build_stationary_manifest(self.config)
        store = StationaryStore(Path(self.config.storage_dir))
        counts = store.counts()
        return {
            "manifest": manifest.public_payload(),
            "connected_handhelds": self.connected_handhelds,
            "pending_receipts": self.pending_receipts + counts["receipt"],
            "pending_echecks": self.pending_echecks + counts["echeck"],
            "pending_challenges": self.pending_challenges + counts["challenge"],
            "calibration_rows": self.calibration_rows + counts["calibration"],
            "auth_required": self.config.ingest_token is not None,
            "rate_limit_per_minute": self.config.rate_limit_per_minute,
            "warnings": list(self.warnings),
        }


def build_stationary_manifest(config: StationaryServerConfig) -> AppNodeManifest:
    config.validate()
    endpoint = f"http://{config.listen_host}:{config.listen_port}"
    manifest = default_manifest(ROLE_BY_PLATFORM[config.platform], node_id=config.node_id, public_endpoint=endpoint)
    modes: list[NodeMode] = []
    if config.enable_pc_vault:
        modes.append(NodeMode.PC_VAULT)
    if config.enable_stationary_witness:
        modes.append(NodeMode.STATIONARY_WITNESS)
    if config.enable_settlement_relay:
        modes.append(NodeMode.SETTLEMENT_RELAY)
    if config.enable_calibration_collector:
        modes.append(NodeMode.CALIBRATION_COLLECTOR)
    return AppNodeManifest(
        node_id=manifest.node_id,
        role=manifest.role,
        modes=tuple(modes),
        protocol_version=manifest.protocol_version,
        public_endpoint=manifest.public_endpoint,
        supports_hardware_key=manifest.supports_hardware_key,
        supports_active_challenge=manifest.supports_active_challenge,
    )
