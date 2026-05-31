"""Pairing payload helpers for handheld-to-stationary pilots."""

from __future__ import annotations

import base64
import json
import secrets
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote, unquote, urlparse


PAIRING_SCHEME = "shakecheck"
PAIRING_HOST = "pair"


@dataclass(frozen=True)
class PairingPayload:
    node_id: str
    base_url: str
    ingest_token: str
    expires_at_unix: int
    protocol_version: str = "shakecheck-app-v0"

    def validate(self, *, now: int | None = None) -> None:
        now = int(time.time()) if now is None else now
        if not self.node_id:
            raise ValueError("node_id is required")
        if not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be http or https")
        if len(self.ingest_token) < 12:
            raise ValueError("ingest_token must be at least 12 characters")
        if self.expires_at_unix <= now:
            raise ValueError("pairing payload is expired")
        _assert_pairing_safe(self.node_id)
        _assert_pairing_safe(self.base_url)
        _assert_pairing_safe(self.ingest_token)

    def to_dict(self, *, now: int | None = None) -> dict[str, Any]:
        self.validate(now=now)
        return {
            "node_id": self.node_id,
            "base_url": self.base_url,
            "ingest_token": self.ingest_token,
            "expires_at_unix": self.expires_at_unix,
            "protocol_version": self.protocol_version,
        }

    def to_deeplink(self, *, now: int | None = None) -> str:
        encoded = base64.urlsafe_b64encode(json.dumps(self.to_dict(now=now), sort_keys=True).encode("utf-8")).decode("ascii")
        return f"{PAIRING_SCHEME}://{PAIRING_HOST}?payload={quote(encoded)}"


def create_pairing_payload(
    *,
    node_id: str,
    base_url: str,
    ttl_seconds: int = 600,
    now: int | None = None,
) -> PairingPayload:
    if ttl_seconds < 60:
        raise ValueError("ttl_seconds must be at least 60")
    now = int(time.time()) if now is None else now
    return PairingPayload(
        node_id=node_id,
        base_url=base_url,
        ingest_token=secrets.token_urlsafe(24),
        expires_at_unix=now + ttl_seconds,
    )


def parse_pairing_deeplink(value: str, *, now: int | None = None) -> PairingPayload:
    parsed = urlparse(value)
    if parsed.scheme != PAIRING_SCHEME or parsed.netloc != PAIRING_HOST:
        raise ValueError("invalid pairing deeplink")
    query = parsed.query
    prefix = "payload="
    if not query.startswith(prefix):
        raise ValueError("pairing deeplink missing payload")
    encoded = unquote(query[len(prefix) :])
    decoded = json.loads(base64.urlsafe_b64decode(encoded.encode("ascii")).decode("utf-8"))
    payload = PairingPayload(
        node_id=decoded["node_id"],
        base_url=decoded["base_url"],
        ingest_token=decoded["ingest_token"],
        expires_at_unix=int(decoded["expires_at_unix"]),
        protocol_version=decoded.get("protocol_version", "shakecheck-app-v0"),
    )
    payload.validate(now=now)
    return payload


def _assert_pairing_safe(value: str) -> None:
    lowered = value.lower()
    for marker in ("raw_gps", "raw_ble", "ble_mac", "mac_address", "social_graph"):
        if marker in lowered:
            raise ValueError(f"pairing payload leaks forbidden marker: {marker}")
