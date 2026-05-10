"""Platform adapter contracts.

Concrete Android/iOS/desktop apps must implement these contracts without
passing raw private context into the shared SDK.
"""

from __future__ import annotations

from typing import Protocol

from .models import LocalContextSummary


class PlatformAdapter(Protocol):
    def collect_context(self) -> LocalContextSummary:
        """Return a privacy-safe local context summary, not raw sensor data."""

    def sign_session(self, payload: str) -> str:
        """Sign a session payload with a platform-protected key."""

    def request_user_consent(self, action: str) -> bool:
        """Ask the user before active witness, vault, or guarantor actions."""

