"""Shared app/network protocol contracts for ShakeCheck apps."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class AppRole(StrEnum):
    ANDROID_HANDHELD = "android_handheld"
    APPLE_HANDHELD = "apple_handheld"
    WINDOWS_STATIONARY = "windows_stationary"
    LINUX_STATIONARY = "linux_stationary"
    MACOS_STATIONARY = "macos_stationary"


class NodeMode(StrEnum):
    HUNT = "hunt"
    WITNESS = "witness"
    WALLET = "wallet"
    LOCAL_RELAY = "local_relay"
    PC_VAULT = "pc_vault"
    STATIONARY_WITNESS = "stationary_witness"
    SETTLEMENT_RELAY = "settlement_relay"
    CALIBRATION_COLLECTOR = "calibration_collector"


class RelayFailureKind(StrEnum):
    RATE_LIMITED = "rate_limited"
    NETWORK_ERROR = "network_error"
    UNAUTHORIZED = "unauthorized"
    REJECTED = "rejected"


@dataclass(frozen=True)
class RelayRetryPolicy:
    max_attempts: int = 4
    initial_backoff_ms: int = 500
    max_backoff_ms: int = 60_000

    def validate(self) -> None:
        if not 1 <= self.max_attempts <= 9:
            raise ValueError("max_attempts must be between 1 and 9")
        if not 100 <= self.initial_backoff_ms <= self.max_backoff_ms:
            raise ValueError("initial_backoff_ms must be between 100 and max_backoff_ms")
        if self.max_backoff_ms > 300_000:
            raise ValueError("max_backoff_ms is too large")

    def should_retry(self, failure: RelayFailureKind, *, attempt: int) -> bool:
        self.validate()
        RelayFailureKind(failure)
        if failure not in {RelayFailureKind.RATE_LIMITED, RelayFailureKind.NETWORK_ERROR}:
            return False
        return 0 <= attempt < self.max_attempts

    def delay_ms(self, *, attempt: int) -> int:
        self.validate()
        if attempt < 0:
            raise ValueError("attempt must be non-negative")
        delay = self.initial_backoff_ms * (2**attempt)
        return min(delay, self.max_backoff_ms)


@dataclass(frozen=True)
class TreasureEpochContract:
    epoch_id: str
    epoch_salt: str
    commitment: str
    reward_budget: float
    starts_at_unix_ms: int
    ends_at_unix_ms: int
    hint_bucket: str = "blind"

    def validate(self) -> None:
        if not self.epoch_id:
            raise ValueError("epoch_id is required")
        if not self.epoch_salt:
            raise ValueError("epoch_salt is required")
        if len(self.commitment) < 32:
            raise ValueError("commitment is too short")
        if self.reward_budget < 0:
            raise ValueError("reward_budget must be non-negative")
        if self.ends_at_unix_ms <= self.starts_at_unix_ms:
            raise ValueError("epoch end must be after start")


@dataclass(frozen=True)
class AppNodeManifest:
    node_id: str
    role: AppRole
    modes: tuple[NodeMode, ...]
    protocol_version: str
    public_endpoint: str | None = None
    supports_hardware_key: bool = False
    supports_active_challenge: bool = False
    privacy_policy: str = "no_raw_device_location_social"

    def validate(self) -> None:
        if not self.node_id:
            raise ValueError("node_id is required")
        AppRole(self.role)
        if not self.modes:
            raise ValueError("at least one mode is required")
        for mode in self.modes:
            NodeMode(mode)
        if not self.protocol_version:
            raise ValueError("protocol_version is required")
        _assert_public_safe(self.node_id)
        if self.public_endpoint:
            _assert_public_safe(self.public_endpoint)
        _assert_public_safe(self.privacy_policy)

    def public_payload(self) -> dict[str, object]:
        self.validate()
        return {
            "node_id": self.node_id,
            "role": self.role.value,
            "modes": [mode.value for mode in self.modes],
            "protocol_version": self.protocol_version,
            "public_endpoint": self.public_endpoint,
            "supports_hardware_key": self.supports_hardware_key,
            "supports_active_challenge": self.supports_active_challenge,
            "privacy_policy": self.privacy_policy,
        }


def default_manifest(role: AppRole, *, node_id: str, public_endpoint: str | None = None) -> AppNodeManifest:
    if role in {AppRole.ANDROID_HANDHELD, AppRole.APPLE_HANDHELD}:
        modes = (NodeMode.HUNT, NodeMode.WITNESS, NodeMode.WALLET, NodeMode.LOCAL_RELAY)
        return AppNodeManifest(
            node_id=node_id,
            role=role,
            modes=modes,
            protocol_version="shakecheck-app-v0",
            public_endpoint=public_endpoint,
            supports_hardware_key=True,
            supports_active_challenge=True,
        )
    modes = (
        NodeMode.PC_VAULT,
        NodeMode.STATIONARY_WITNESS,
        NodeMode.SETTLEMENT_RELAY,
        NodeMode.CALIBRATION_COLLECTOR,
    )
    return AppNodeManifest(
        node_id=node_id,
        role=role,
        modes=modes,
        protocol_version="shakecheck-app-v0",
        public_endpoint=public_endpoint,
        supports_hardware_key=True,
        supports_active_challenge=True,
    )


def _assert_public_safe(value: str) -> None:
    forbidden = (
        "raw_gps",
        "raw_ble",
        "raw_wifi",
        "ble_mac",
        "wifi_mac",
        "mac_address",
        "device_mac",
        "bssid",
        "ssid",
        "social_graph",
        "device_imei",
    )
    lowered = value.lower()
    for marker in forbidden:
        if marker in lowered:
            raise ValueError(f"public app protocol field leaks forbidden marker: {marker}")
