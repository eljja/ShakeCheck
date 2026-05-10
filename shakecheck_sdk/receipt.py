"""App-facing local proof receipt API.

This module is still prototype cryptography. It gives Android, iOS, desktop,
and simulator code a stable API shape before production PQ signatures and ZK
proofs are introduced.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field

from .envelope import build_public_envelope, public_envelope_dict
from .models import ActionPurpose, AuthConfidence, DeviceBinding, LocalContextSummary, PublicProofEnvelope, ShakeIntent
from .scoring import ProofEvaluation, evaluate_action


def _canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _hash(parts: list[str | bytes]) -> str:
    digest = hashlib.sha256()
    for part in parts:
        if isinstance(part, str):
            digest.update(part.encode("utf-8"))
        else:
            digest.update(part)
        digest.update(b"\x1f")
    return digest.hexdigest()


def _sign(secret: bytes, payload: str) -> str:
    return hmac.new(secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()


def _verify(secret: bytes, payload: str, signature: str) -> bool:
    return hmac.compare_digest(_sign(secret, payload), signature)


@dataclass(frozen=True)
class SDKDevice:
    binding: DeviceBinding
    secret: bytes = field(default_factory=lambda: secrets.token_bytes(32))

    def rotating_pseudonym(self, *, purpose: ActionPurpose, epoch: str, coarse_cell: str) -> str:
        message = f"{purpose.value}|{epoch}|{coarse_cell}".encode("utf-8")
        return hmac.new(self.secret, message, hashlib.sha256).hexdigest()

    def nullifier(self, *, purpose: ActionPurpose, event_id: str, epoch: str) -> str:
        return _hash(["ShakeCheck", "sdk-nullifier", purpose.value, event_id, epoch, self.secret])


@dataclass(frozen=True)
class SDKWitnessReceipt:
    witness_pseudonym: str
    witness_nullifier: str
    independence_score: float
    signature: str


@dataclass(frozen=True)
class SDKProofReceipt:
    event_id: str
    intent: ShakeIntent
    context_commitment: str
    sender_pseudonym: str
    receiver_pseudonym: str
    sender_nullifier: str
    receiver_nullifier: str
    sender_signature: str
    receiver_signature: str
    witnesses: tuple[SDKWitnessReceipt, ...]
    envelope: PublicProofEnvelope
    evaluation: ProofEvaluation

    def public_payload(self) -> dict[str, object]:
        from .decision import decide_receipt

        decision = decide_receipt(self)
        return {
            **public_envelope_dict(self.envelope),
            "sender_pseudonym": self.sender_pseudonym,
            "receiver_pseudonym": self.receiver_pseudonym,
            "sender_nullifier": self.sender_nullifier,
            "receiver_nullifier": self.receiver_nullifier,
            "witness_count": len(self.witnesses),
            "witness_nullifiers": [receipt.witness_nullifier for receipt in self.witnesses],
            "accepted": self.evaluation.accepted,
            "decision": decision.status.value,
            "decision_label": decision.user_label,
            "finality": decision.finality,
            "reasons": self.evaluation.reasons,
        }


def _context_commitment(*, sender: SDKDevice, intent: ShakeIntent, context: LocalContextSummary) -> str:
    quantized = (
        f"cell:{context.coarse_cell}|time:{context.time_bucket}|"
        f"rf:{context.rf_entropy_bucket}|loc:{round(context.location_consistency, 2)}|k:{context.k_anonymity}"
    )
    return _hash(["ShakeCheck", "sdk-context", intent.purpose.value, intent.epoch, sender.secret, quantized])


def _event_payload(
    *,
    intent: ShakeIntent,
    context: LocalContextSummary,
    sender_pseudonym: str,
    receiver_pseudonym: str,
    context_commitment: str,
) -> dict[str, object]:
    return {
        "purpose": intent.purpose.value,
        "epoch": intent.epoch,
        "amount_bucket": _amount_bucket(intent.amount),
        "risk_bucket": _risk_bucket(intent.risk),
        "coarse_cell": context.coarse_cell,
        "time_bucket": context.time_bucket,
        "sender_pseudonym": sender_pseudonym,
        "receiver_pseudonym": receiver_pseudonym,
        "context_commitment": context_commitment,
    }


def _amount_bucket(amount: float) -> str:
    if amount <= 5:
        return "micro"
    if amount <= 50:
        return "small"
    if amount <= 500:
        return "guarded"
    if amount <= 10_000:
        return "high"
    return "institutional"


def _risk_bucket(risk: float) -> str:
    if risk < 0.25:
        return "low"
    if risk < 0.60:
        return "medium"
    if risk < 0.85:
        return "high"
    return "critical"


def confidence_from_receipt_inputs(
    *,
    sender: SDKDevice,
    receiver: SDKDevice,
    witnesses: tuple[SDKDevice, ...],
    context: LocalContextSummary,
) -> AuthConfidence:
    independent = [
        witness
        for witness in witnesses
        if witness.binding.person_cluster_hint
        not in {sender.binding.person_cluster_hint, receiver.binding.person_cluster_hint}
    ]
    witness_continuity = min(1.0, len(independent) / 3.0)
    social_independence = min(1.0, len({w.binding.person_cluster_hint for w in independent}) / 3.0)
    context_continuity = min(1.0, context.rf_entropy_bucket / 5.0) * context.location_consistency
    trust = (sender.binding.trust_score + receiver.binding.trust_score) / 2.0
    revoked_penalty = 1.0 if sender.binding.revoked or receiver.binding.revoked else 0.0
    return AuthConfidence(
        device_continuity=trust,
        key_continuity=max(0.0, 1.0 - revoked_penalty),
        context_continuity=context_continuity,
        witness_continuity=witness_continuity,
        social_independence=social_independence,
        behavior_continuity=0.5,
        theft_risk=0.15 + revoked_penalty,
        sybil_risk=max(0.0, 1.0 - social_independence),
        linkability_risk=0.10,
    )


def create_proof_receipt(
    *,
    sender: SDKDevice,
    receiver: SDKDevice,
    witnesses: tuple[SDKDevice, ...],
    context: LocalContextSummary,
    intent: ShakeIntent,
    min_k_anonymity: int = 20,
) -> SDKProofReceipt:
    sender.binding.validate()
    receiver.binding.validate()
    context.validate()
    intent.validate()

    sender_pid = sender.rotating_pseudonym(
        purpose=intent.purpose,
        epoch=intent.epoch,
        coarse_cell=context.coarse_cell,
    )
    receiver_pid = receiver.rotating_pseudonym(
        purpose=intent.purpose,
        epoch=intent.epoch,
        coarse_cell=context.coarse_cell,
    )
    commitment = _context_commitment(sender=sender, intent=intent, context=context)
    payload = _event_payload(
        intent=intent,
        context=context,
        sender_pseudonym=sender_pid,
        receiver_pseudonym=receiver_pid,
        context_commitment=commitment,
    )
    event_id = _hash(["ShakeCheck", "sdk-event", _canonical_json(payload)])
    signed_payload = _canonical_json({"event_id": event_id, **payload})
    witness_receipts: list[SDKWitnessReceipt] = []
    for witness in witnesses:
        witness_pid = witness.rotating_pseudonym(
            purpose=ActionPurpose.AUTH,
            epoch=intent.epoch,
            coarse_cell=context.coarse_cell,
        )
        witness_nullifier = witness.nullifier(purpose=ActionPurpose.AUTH, event_id=event_id, epoch=intent.epoch)
        independence = (
            0.15
            if witness.binding.person_cluster_hint
            in {sender.binding.person_cluster_hint, receiver.binding.person_cluster_hint}
            else 1.0
        )
        witness_payload = _canonical_json(
            {
                "event_id": event_id,
                "witness_pseudonym": witness_pid,
                "witness_nullifier": witness_nullifier,
                "independence": independence,
            }
        )
        witness_receipts.append(
            SDKWitnessReceipt(
                witness_pseudonym=witness_pid,
                witness_nullifier=witness_nullifier,
                independence_score=independence,
                signature=_sign(witness.secret, witness_payload),
            )
        )

    confidence = confidence_from_receipt_inputs(
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=context,
    )
    evaluation = evaluate_action(
        intent=intent,
        confidence=confidence,
        context=context,
        min_k_anonymity=min_k_anonymity,
    )
    envelope = build_public_envelope(
        event_id=event_id,
        purpose=intent.purpose,
        epoch=intent.epoch,
        rotating_pseudonym=sender_pid,
        nullifier=sender.nullifier(purpose=intent.purpose, event_id=event_id, epoch=intent.epoch),
        context_commitment=commitment,
        score=evaluation.score,
    )
    return SDKProofReceipt(
        event_id=event_id,
        intent=intent,
        context_commitment=commitment,
        sender_pseudonym=sender_pid,
        receiver_pseudonym=receiver_pid,
        sender_nullifier=sender.nullifier(purpose=intent.purpose, event_id=event_id, epoch=intent.epoch),
        receiver_nullifier=receiver.nullifier(purpose=intent.purpose, event_id=event_id, epoch=intent.epoch),
        sender_signature=_sign(sender.secret, signed_payload),
        receiver_signature=_sign(receiver.secret, signed_payload),
        witnesses=tuple(witness_receipts),
        envelope=envelope,
        evaluation=evaluation,
    )


def verify_proof_receipt(
    *,
    receipt: SDKProofReceipt,
    sender: SDKDevice,
    receiver: SDKDevice,
    witnesses: tuple[SDKDevice, ...],
    context: LocalContextSummary,
    min_k_anonymity: int = 20,
) -> ProofEvaluation:
    rebuilt = create_proof_receipt(
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=context,
        intent=receipt.intent,
        min_k_anonymity=min_k_anonymity,
    )
    reasons: list[str] = list(receipt.evaluation.reasons)
    if rebuilt.event_id != receipt.event_id:
        reasons.append("event id mismatch")
    if rebuilt.context_commitment != receipt.context_commitment:
        reasons.append("context commitment mismatch")
    if not _verify(sender.secret, _signed_payload_from_receipt(receipt, context), receipt.sender_signature):
        reasons.append("sender signature invalid")
    if not _verify(receiver.secret, _signed_payload_from_receipt(receipt, context), receipt.receiver_signature):
        reasons.append("receiver signature invalid")
    if [w.witness_nullifier for w in rebuilt.witnesses] != [w.witness_nullifier for w in receipt.witnesses]:
        reasons.append("witness set mismatch")

    return ProofEvaluation(
        accepted=not reasons,
        score=rebuilt.evaluation.score,
        threshold=rebuilt.evaluation.threshold,
        score_bucket=rebuilt.evaluation.score_bucket,
        reasons=tuple(reasons),
    )


def _signed_payload_from_receipt(receipt: SDKProofReceipt, context: LocalContextSummary) -> str:
    payload = _event_payload(
        intent=receipt.intent,
        context=context,
        sender_pseudonym=receipt.sender_pseudonym,
        receiver_pseudonym=receipt.receiver_pseudonym,
        context_commitment=receipt.context_commitment,
    )
    return _canonical_json({"event_id": receipt.event_id, **payload})
