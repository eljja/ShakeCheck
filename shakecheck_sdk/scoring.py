"""Shared scoring helpers for app-facing ShakeCheck SDK."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .models import ActionPurpose, AuthConfidence, LocalContextSummary, ShakeIntent


@dataclass(frozen=True)
class ScoreWeights:
    device: float = 0.22
    key: float = 0.18
    context: float = 0.18
    witness: float = 0.22
    social: float = 0.10
    behavior: float = 0.10
    theft: float = 0.35
    sybil: float = 0.35
    linkability: float = 0.30


@dataclass(frozen=True)
class ProofEvaluation:
    accepted: bool
    score: float
    threshold: float
    score_bucket: str
    reasons: tuple[str, ...]


def context_score(context: LocalContextSummary, *, min_k_anonymity: int = 20) -> float:
    context.validate()
    k_factor = min(1.0, context.k_anonymity / max(1, min_k_anonymity))
    rf_factor = context.rf_entropy_bucket / 5.0
    return max(0.0, min(1.0, rf_factor * context.location_consistency * k_factor))


def weighted_auth_score(confidence: AuthConfidence, weights: ScoreWeights | None = None) -> float:
    weights = weights or ScoreWeights()
    positive = (
        confidence.device_continuity * weights.device
        + confidence.key_continuity * weights.key
        + confidence.context_continuity * weights.context
        + confidence.witness_continuity * weights.witness
        + confidence.social_independence * weights.social
        + confidence.behavior_continuity * weights.behavior
    )
    negative = (
        confidence.theft_risk * weights.theft
        + confidence.sybil_risk * weights.sybil
        + confidence.linkability_risk * weights.linkability
    )
    return max(0.0, positive - negative)


def action_threshold(intent: ShakeIntent) -> float:
    intent.validate()
    amount_component = 0.0
    if intent.purpose == ActionPurpose.PAYMENT:
        amount_component = 0.10 * math.log10(max(1.0, intent.amount + 1.0))
    if intent.purpose == ActionPurpose.RECOVERY:
        amount_component = 0.20
    if intent.purpose == ActionPurpose.MINING:
        amount_component = -0.05
    return max(0.10, 0.45 + 0.35 * intent.risk + amount_component)


def bucket_score(score: float) -> str:
    if score >= 0.85:
        return "very_high"
    if score >= 0.70:
        return "high"
    if score >= 0.50:
        return "medium"
    if score >= 0.30:
        return "low"
    return "very_low"


def evaluate_action(
    *,
    intent: ShakeIntent,
    confidence: AuthConfidence,
    context: LocalContextSummary,
    min_k_anonymity: int = 20,
) -> ProofEvaluation:
    reasons: list[str] = []
    auth = weighted_auth_score(confidence)
    ctx = context_score(context, min_k_anonymity=min_k_anonymity)
    score = 0.70 * auth + 0.30 * ctx
    threshold = action_threshold(intent)

    if context.k_anonymity < min_k_anonymity:
        reasons.append(f"k-anonymity too small: {context.k_anonymity} < {min_k_anonymity}")
    if score < threshold:
        reasons.append(f"score below threshold: {score:.3f} < {threshold:.3f}")

    return ProofEvaluation(
        accepted=not reasons,
        score=score,
        threshold=threshold,
        score_bucket=bucket_score(score),
        reasons=tuple(reasons),
    )

