"""Policy/risk decision layer for ShakeCheck apps.

Apps should use this layer instead of reimplementing decision logic in UI code.
The output is intentionally product-facing: instant, pending, guarded, limited,
or rejected.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import ActionPurpose, DecisionStatus, ShakeIntent
from .receipt import SDKProofReceipt


@dataclass(frozen=True)
class RiskPolicy:
    min_instant_score_margin: float = 0.0
    pending_score_margin: float = -0.30
    high_value_threshold: float = 500.0
    institutional_threshold: float = 10_000.0
    min_witnesses_for_instant: int = 3
    allow_instant_high_value: bool = False


@dataclass(frozen=True)
class Decision:
    status: DecisionStatus
    user_label: str
    finality: str
    reasons: tuple[str, ...]


def decide_receipt(receipt: SDKProofReceipt, *, policy: RiskPolicy | None = None) -> Decision:
    policy = policy or RiskPolicy()
    intent = receipt.intent
    margin = receipt.evaluation.score - receipt.evaluation.threshold
    witness_count = len(receipt.witnesses)
    reasons: list[str] = list(receipt.evaluation.reasons)

    if intent.purpose == ActionPurpose.MINING:
        if receipt.evaluation.accepted and witness_count >= policy.min_witnesses_for_instant:
            return Decision(DecisionStatus.MINING_OK, "채굴 가능", "reward_pending", tuple(reasons))
        reasons.append("mining proof below reward threshold")
        return Decision(DecisionStatus.MINING_LIMITED, "제한 채굴", "limited_reward", tuple(reasons))

    if intent.purpose == ActionPurpose.RECOVERY:
        if margin >= policy.pending_score_margin:
            reasons.append("recovery requires delay and quorum")
            return Decision(DecisionStatus.RECOVERY_GUARDED, "보호 복구", "delayed", tuple(reasons))
        reasons.append("recovery evidence too weak")
        return Decision(DecisionStatus.RECOVERY_REJECT, "복구 거절", "none", tuple(reasons))

    if intent.purpose == ActionPurpose.NODE_SERVICE:
        if receipt.evaluation.accepted:
            return Decision(DecisionStatus.SERVICE_OK, "서비스 node 가능", "service_epoch", tuple(reasons))
        reasons.append("service proof limited by policy")
        return Decision(DecisionStatus.SERVICE_LIMITED, "서비스 node 제한", "limited_service", tuple(reasons))

    if intent.amount >= policy.institutional_threshold:
        reasons.append("institutional amount requires settlement finality")
        return Decision(DecisionStatus.REJECT_OR_ESCROW, "거절 또는 별도 escrow", "external_required", tuple(reasons))

    if intent.amount >= policy.high_value_threshold and not policy.allow_instant_high_value:
        if margin >= policy.pending_score_margin:
            reasons.append("high value requires guarded settlement")
            return Decision(DecisionStatus.PENDING_OR_GUARDED, "보류/보호 승인", "pending", tuple(reasons))
        reasons.append("high value evidence too weak")
        return Decision(DecisionStatus.REJECT_OR_ESCROW, "거절 또는 별도 escrow", "none", tuple(reasons))

    if (
        receipt.evaluation.accepted
        and margin >= policy.min_instant_score_margin
        and witness_count >= policy.min_witnesses_for_instant
    ):
        return Decision(DecisionStatus.INSTANT_OK, "즉시 승인 가능", "local_instant", tuple(reasons))

    if margin >= policy.pending_score_margin:
        reasons.append("insufficient margin for instant finality")
        return Decision(DecisionStatus.PENDING_OR_GUARDED, "보류/보호 승인", "pending", tuple(reasons))

    reasons.append("evidence below acceptance policy")
    return Decision(DecisionStatus.REJECT_OR_ESCROW, "거절 또는 별도 escrow", "none", tuple(reasons))

