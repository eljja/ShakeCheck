"""ShakeCheck shared SDK prototype.

This package is the app-facing API layer. It wraps the simulator prototype
into stable models and state machines that Android, iOS, desktop, and future
node implementations can share.
"""

from .models import (
    ActionPurpose,
    AuthConfidence,
    DeviceBinding,
    LocalContextSummary,
    PaymentStatus,
    PublicProofEnvelope,
    ShakeIntent,
)
from .state_machine import PaymentStateMachine, StateTransitionError

__all__ = [
    "ActionPurpose",
    "AuthConfidence",
    "DeviceBinding",
    "LocalContextSummary",
    "PaymentStatus",
    "PublicProofEnvelope",
    "ShakeIntent",
    "PaymentStateMachine",
    "StateTransitionError",
]

