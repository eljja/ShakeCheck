"""PC Vault policy engine.

The vault is a user-intent firewall. It does not increase consensus power and
does not automatically guarantee third-party transactions.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum

from shakecheck_sdk import DecisionStatus, SDKProofReceipt, decide_receipt


class VaultAction(StrEnum):
    COSIGN_PAYMENT = "cosign_payment"
    REGISTER_DEVICE = "register_device"
    RECOVERY_APPROVAL = "recovery_approval"
    EMERGENCY_FREEZE = "emergency_freeze"


class VaultStatus(StrEnum):
    APPROVED = "approved"
    REQUIRES_DELAY = "requires_delay"
    REQUIRES_USER_CONFIRMATION = "requires_user_confirmation"
    REJECTED = "rejected"
    FROZEN = "frozen"


@dataclass(frozen=True)
class VaultPolicy:
    daily_mobile_limit: float = 50.0
    guarded_limit: float = 1_000.0
    vault_limit: float = 50_000.0
    recovery_delay_seconds: int = 604_800
    require_confirmation_above: float = 100.0
    frozen: bool = False

    def validate(self) -> None:
        if self.daily_mobile_limit < 0:
            raise ValueError("daily_mobile_limit must be non-negative")
        if self.guarded_limit < self.daily_mobile_limit:
            raise ValueError("guarded_limit must be >= daily_mobile_limit")
        if self.vault_limit < self.guarded_limit:
            raise ValueError("vault_limit must be >= guarded_limit")
        if self.recovery_delay_seconds < 0:
            raise ValueError("recovery_delay_seconds must be non-negative")


@dataclass(frozen=True)
class VaultRequest:
    action: VaultAction
    amount: float
    created_at_seconds: int
    user_confirmed: bool = False
    receipt: SDKProofReceipt | None = None

    @property
    def request_id(self) -> str:
        payload = {
            "action": self.action.value,
            "amount": self.amount,
            "created_at_seconds": self.created_at_seconds,
            "event_id": self.receipt.event_id if self.receipt else None,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VaultDecision:
    status: VaultStatus
    request_id: str
    effective_after_seconds: int | None
    reasons: tuple[str, ...]


def evaluate_vault_request(*, request: VaultRequest, policy: VaultPolicy) -> VaultDecision:
    policy.validate()
    reasons: list[str] = []
    if policy.frozen and request.action != VaultAction.EMERGENCY_FREEZE:
        reasons.append("vault is frozen")
        return VaultDecision(VaultStatus.FROZEN, request.request_id, None, tuple(reasons))

    if request.amount < 0:
        reasons.append("negative amount rejected")
        return VaultDecision(VaultStatus.REJECTED, request.request_id, None, tuple(reasons))

    if request.action == VaultAction.EMERGENCY_FREEZE:
        return VaultDecision(VaultStatus.APPROVED, request.request_id, None, ("freeze requested",))

    if request.action == VaultAction.RECOVERY_APPROVAL:
        reasons.append("recovery requires delay")
        return VaultDecision(
            VaultStatus.REQUIRES_DELAY,
            request.request_id,
            request.created_at_seconds + policy.recovery_delay_seconds,
            tuple(reasons),
        )

    if request.amount > policy.vault_limit:
        reasons.append("amount exceeds vault limit")
        return VaultDecision(VaultStatus.REJECTED, request.request_id, None, tuple(reasons))

    if request.receipt is not None:
        sdk_decision = decide_receipt(request.receipt)
        if sdk_decision.status == DecisionStatus.REJECT_OR_ESCROW:
            reasons.append("SDK decision requires external flow")
            return VaultDecision(VaultStatus.REJECTED, request.request_id, None, tuple(reasons))
        if sdk_decision.status == DecisionStatus.PENDING_OR_GUARDED:
            reasons.append("SDK decision requires guarded flow")

    if request.amount > policy.guarded_limit:
        reasons.append("amount exceeds guarded limit; delay required")
        return VaultDecision(
            VaultStatus.REQUIRES_DELAY,
            request.request_id,
            request.created_at_seconds + 86_400,
            tuple(reasons),
        )

    if request.amount >= policy.require_confirmation_above and not request.user_confirmed:
        reasons.append("user confirmation required")
        return VaultDecision(VaultStatus.REQUIRES_USER_CONFIRMATION, request.request_id, None, tuple(reasons))

    return VaultDecision(VaultStatus.APPROVED, request.request_id, None, tuple(reasons))

