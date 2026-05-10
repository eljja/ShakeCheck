"""Platform adapter contracts.

Concrete Android/iOS/desktop apps must implement these contracts without
passing raw private context into the shared SDK.
"""

from __future__ import annotations

from typing import Protocol

from .context import RawObservation, summarize_observation
from .models import LocalContextSummary


class PlatformAdapter(Protocol):
    def collect_context(self) -> LocalContextSummary:
        """Return a privacy-safe local context summary, not raw sensor data."""

    def sign_session(self, payload: str) -> str:
        """Sign a session payload with a platform-protected key."""

    def request_user_consent(self, action: str) -> bool:
        """Ask the user before active witness, vault, or guarantor actions."""


class MockPlatformAdapter:
    """Deterministic adapter for SDK tests and app scaffolds."""

    def __init__(self, observation: RawObservation, *, consent: bool = True) -> None:
        self.observation = observation
        self.consent = consent

    def collect_context(self) -> LocalContextSummary:
        return summarize_observation(self.observation)

    def sign_session(self, payload: str) -> str:
        # Real apps must replace this with platform keychain/keystore signing.
        return f"mock-signature:{len(payload)}"

    def request_user_consent(self, action: str) -> bool:
        return self.consent and bool(action)
