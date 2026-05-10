"""SDK state machines."""

from __future__ import annotations

from dataclasses import dataclass

from .models import PaymentStatus


class StateTransitionError(ValueError):
    pass


ALLOWED_PAYMENT_TRANSITIONS: dict[PaymentStatus, set[PaymentStatus]] = {
    PaymentStatus.DRAFT: {PaymentStatus.BILATERAL_SIGNED, PaymentStatus.REJECTED, PaymentStatus.EXPIRED},
    PaymentStatus.BILATERAL_SIGNED: {
        PaymentStatus.PENDING_EXTERNAL_RECOGNITION,
        PaymentStatus.GUARDED,
        PaymentStatus.REJECTED,
        PaymentStatus.EXPIRED,
    },
    PaymentStatus.PENDING_EXTERNAL_RECOGNITION: {
        PaymentStatus.CAPTURED,
        PaymentStatus.GUARDED,
        PaymentStatus.REJECTED,
        PaymentStatus.EXPIRED,
    },
    PaymentStatus.GUARDED: {PaymentStatus.CAPTURED, PaymentStatus.REJECTED, PaymentStatus.EXPIRED},
    PaymentStatus.CAPTURED: {PaymentStatus.SETTLED, PaymentStatus.REJECTED},
    PaymentStatus.SETTLED: set(),
    PaymentStatus.EXPIRED: set(),
    PaymentStatus.REJECTED: set(),
}


@dataclass
class PaymentStateMachine:
    status: PaymentStatus = PaymentStatus.DRAFT

    def transition(self, next_status: PaymentStatus) -> PaymentStatus:
        allowed = ALLOWED_PAYMENT_TRANSITIONS[self.status]
        if next_status not in allowed:
            raise StateTransitionError(f"invalid transition: {self.status} -> {next_status}")
        self.status = next_status
        return self.status

    @property
    def final(self) -> bool:
        return self.status in {PaymentStatus.SETTLED, PaymentStatus.EXPIRED, PaymentStatus.REJECTED}

