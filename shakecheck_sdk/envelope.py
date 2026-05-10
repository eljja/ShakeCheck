"""Public proof envelope helpers."""

from __future__ import annotations

from .models import ActionPurpose, PublicProofEnvelope
from .scoring import bucket_score


def build_public_envelope(
    *,
    event_id: str,
    purpose: ActionPurpose,
    epoch: str,
    rotating_pseudonym: str,
    nullifier: str,
    context_commitment: str,
    score: float,
    policy_version: str = "privacy-v1",
) -> PublicProofEnvelope:
    envelope = PublicProofEnvelope(
        event_id=event_id,
        purpose=purpose,
        epoch=epoch,
        rotating_pseudonym=rotating_pseudonym,
        nullifier=nullifier,
        context_commitment=context_commitment,
        score_bucket=bucket_score(score),
        policy_version=policy_version,
    )
    envelope.validate_public_only()
    return envelope


def public_envelope_dict(envelope: PublicProofEnvelope) -> dict[str, str]:
    envelope.validate_public_only()
    return {
        "event_id": envelope.event_id,
        "purpose": envelope.purpose.value,
        "epoch": envelope.epoch,
        "rotating_pseudonym": envelope.rotating_pseudonym,
        "nullifier": envelope.nullifier,
        "context_commitment": envelope.context_commitment,
        "score_bucket": envelope.score_bucket,
        "policy_version": envelope.policy_version,
    }

