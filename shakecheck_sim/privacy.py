"""Privacy-preserving primitives for the ShakeCheck prototype.

These functions are not production cryptography. They model the protocol rules:
raw personal context stays local, while public data is purpose-bound,
epoch-rotated, and unlinkable where possible.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass


def _hash(parts: list[str | bytes]) -> str:
    digest = hashlib.sha256()
    for part in parts:
        if isinstance(part, str):
            digest.update(part.encode("utf-8"))
        else:
            digest.update(part)
        digest.update(b"\x1f")
    return digest.hexdigest()


def new_secret() -> bytes:
    return secrets.token_bytes(32)


def purpose_commitment(
    *,
    purpose: str,
    epoch: str,
    local_secret: bytes,
    quantized_value: str,
    nonce: str,
) -> str:
    """Create a purpose-bound commitment without exposing the raw value."""

    return _hash(
        [
            "ShakeCheck",
            "commitment",
            purpose,
            epoch,
            local_secret,
            quantized_value,
            nonce,
        ]
    )


def rotating_pseudonym(
    *,
    purpose: str,
    epoch: str,
    coarse_cell: str,
    device_secret: bytes,
) -> str:
    message = f"{purpose}|{epoch}|{coarse_cell}".encode("utf-8")
    return hmac.new(device_secret, message, hashlib.sha256).hexdigest()


def nullifier(
    *,
    purpose: str,
    event_id: str,
    epoch: str,
    secret: bytes,
) -> str:
    return _hash(["ShakeCheck", "nullifier", purpose, event_id, epoch, secret])


def sign_hmac(secret: bytes, payload: str) -> str:
    return hmac.new(secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_hmac(secret: bytes, payload: str, signature: str) -> bool:
    expected = sign_hmac(secret, payload)
    return hmac.compare_digest(expected, signature)


@dataclass(frozen=True)
class PrivacyPolicy:
    min_k_anonymity: int = 20
    epoch_hours: int = 24
    allow_raw_location_upload: bool = False
    allow_raw_rf_upload: bool = False
    allow_stable_global_id: bool = False

    def validate_public_fields(self, public_fields: dict[str, str]) -> list[str]:
        violations: list[str] = []
        forbidden_names = {
            "raw_location",
            "raw_rf",
            "mac",
            "bssid",
            "ssid",
            "imei",
            "serial",
            "stable_device_id",
            "social_edge",
            "behavior_trace",
        }
        for key in public_fields:
            lowered = key.lower()
            if lowered in forbidden_names:
                violations.append(f"forbidden public field: {key}")
        return violations

