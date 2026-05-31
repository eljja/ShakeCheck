"""Privacy-safe encounter beacon contract for handheld apps."""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass


FORBIDDEN_PUBLIC_MARKERS = (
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
    "latitude",
    "longitude",
    "cbperipheral",
    "uuidstring",
)


@dataclass(frozen=True)
class RotatingPseudonymConfig:
    """Inputs used inside a device to derive an unlinkable public beacon id."""

    device_secret: bytes
    epoch_id: str
    time_bucket: str
    purpose: str = "encounter"
    output_bytes: int = 16

    def validate(self) -> None:
        if len(self.device_secret) < 16:
            raise ValueError("device_secret must be at least 16 bytes")
        if not self.epoch_id:
            raise ValueError("epoch_id is required")
        if not self.time_bucket:
            raise ValueError("time_bucket is required")
        if not 8 <= self.output_bytes <= 32:
            raise ValueError("output_bytes must be between 8 and 32")
        _assert_public_safe(self.epoch_id)
        _assert_public_safe(self.time_bucket)
        _assert_public_safe(self.purpose)


@dataclass(frozen=True)
class ShakeBeaconFrame:
    """Public BLE/Nearby payload advertised by a handheld ShakeCheck node."""

    protocol_version: str
    epoch_id: str
    rotating_pseudonym: str
    capabilities: tuple[str, ...]
    not_before_ms: int
    not_after_ms: int

    def validate(self) -> None:
        if not self.protocol_version:
            raise ValueError("protocol_version is required")
        if not self.epoch_id:
            raise ValueError("epoch_id is required")
        if len(self.rotating_pseudonym) < 16:
            raise ValueError("rotating_pseudonym is too short")
        if not _is_hex(self.rotating_pseudonym):
            raise ValueError("rotating_pseudonym must be hex")
        if self.not_after_ms <= self.not_before_ms:
            raise ValueError("not_after_ms must be after not_before_ms")
        _assert_public_safe(self.protocol_version)
        _assert_public_safe(self.epoch_id)
        _assert_public_safe(self.rotating_pseudonym)
        for capability in self.capabilities:
            _assert_public_safe(capability)

    def public_payload(self) -> dict[str, object]:
        self.validate()
        return {
            "protocol_version": self.protocol_version,
            "epoch_id": self.epoch_id,
            "rotating_pseudonym": self.rotating_pseudonym,
            "capabilities": list(self.capabilities),
            "not_before_ms": self.not_before_ms,
            "not_after_ms": self.not_after_ms,
        }


def derive_rotating_pseudonym(config: RotatingPseudonymConfig) -> str:
    """Derive a deterministic per-epoch pseudonym without exposing device ids."""

    config.validate()
    message = "|".join((config.purpose, config.epoch_id, config.time_bucket)).encode("utf-8")
    digest = hmac.new(config.device_secret, message, hashlib.sha256).digest()
    return digest[: config.output_bytes].hex()


def build_beacon_frame(
    *,
    config: RotatingPseudonymConfig,
    protocol_version: str = "shakecheck-beacon-v0",
    capabilities: tuple[str, ...] = ("hunt", "witness", "local_relay"),
    not_before_ms: int,
    not_after_ms: int,
) -> ShakeBeaconFrame:
    frame = ShakeBeaconFrame(
        protocol_version=protocol_version,
        epoch_id=config.epoch_id,
        rotating_pseudonym=derive_rotating_pseudonym(config),
        capabilities=capabilities,
        not_before_ms=not_before_ms,
        not_after_ms=not_after_ms,
    )
    frame.validate()
    return frame


def assert_beacon_public_safe(frame: ShakeBeaconFrame) -> None:
    encoded = repr(frame.public_payload())
    _assert_public_safe(encoded)


def _assert_public_safe(value: str) -> None:
    lowered = value.lower()
    for marker in FORBIDDEN_PUBLIC_MARKERS:
        if marker in lowered:
            raise ValueError(f"public beacon field leaks forbidden marker: {marker}")


def _is_hex(value: str) -> bool:
    try:
        bytes.fromhex(value)
    except ValueError:
        return False
    return len(value) % 2 == 0
