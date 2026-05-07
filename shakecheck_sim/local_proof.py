"""Local Proof-of-Shake prototype.

The prototype models event commitments, sender/receiver receipts, witness
receipts, rotating pseudonyms, and nullifiers. Real BLE/Wi-Fi/UWB collection
and production post-quantum signatures are intentionally not implemented here.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from hashlib import sha256
from typing import Iterable

from .privacy import (
    PrivacyPolicy,
    new_secret,
    nullifier,
    purpose_commitment,
    rotating_pseudonym,
    sign_hmac,
    verify_hmac,
)


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass
class Device:
    label: str
    person_cluster: str
    trust_score: float = 0.5
    secret: bytes = field(default_factory=new_secret)

    def pseudonym(self, *, purpose: str, epoch: str, coarse_cell: str) -> str:
        return rotating_pseudonym(
            purpose=purpose,
            epoch=epoch,
            coarse_cell=coarse_cell,
            device_secret=self.secret,
        )


@dataclass(frozen=True)
class LocalContext:
    coarse_cell: str
    time_bucket: str
    rf_entropy_bucket: int
    location_consistency: float
    k_anonymity: int

    def quantized(self) -> str:
        return (
            f"cell:{self.coarse_cell}|time:{self.time_bucket}|"
            f"rf:{self.rf_entropy_bucket}|loc:{round(self.location_consistency, 2)}"
        )


@dataclass(frozen=True)
class WitnessReceipt:
    witness_pseudonym: str
    witness_nullifier: str
    context_commitment: str
    independence_score: float
    signature: str


@dataclass(frozen=True)
class ShakeReceipt:
    event_id: str
    purpose: str
    epoch: str
    sender_pseudonym: str
    receiver_pseudonym: str
    sender_nullifier: str
    receiver_nullifier: str
    context_commitment: str
    sender_signature: str
    receiver_signature: str
    witnesses: tuple[WitnessReceipt, ...]

    def public_fields(self) -> dict[str, str]:
        return {
            "event_id": self.event_id,
            "purpose": self.purpose,
            "epoch": self.epoch,
            "sender_pseudonym": self.sender_pseudonym,
            "receiver_pseudonym": self.receiver_pseudonym,
            "sender_nullifier": self.sender_nullifier,
            "receiver_nullifier": self.receiver_nullifier,
            "context_commitment": self.context_commitment,
        }


def _event_id(payload: dict[str, object]) -> str:
    return sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _base_payload(
    *,
    purpose: str,
    epoch: str,
    amount: float,
    coarse_cell: str,
    time_bucket: str,
    sender_pid: str,
    receiver_pid: str,
    context_commitment: str,
) -> dict[str, object]:
    return {
        "purpose": purpose,
        "epoch": epoch,
        "amount_bucket": bucket_amount(amount),
        "coarse_cell": coarse_cell,
        "time_bucket": time_bucket,
        "sender_pid": sender_pid,
        "receiver_pid": receiver_pid,
        "context_commitment": context_commitment,
    }


def bucket_amount(amount: float) -> str:
    if amount <= 5:
        return "micro"
    if amount <= 50:
        return "small"
    if amount <= 500:
        return "guarded"
    if amount <= 10_000:
        return "high"
    return "institutional"


def create_shake_receipt(
    *,
    sender: Device,
    receiver: Device,
    witnesses: Iterable[Device],
    context: LocalContext,
    purpose: str,
    epoch: str,
    amount: float,
) -> ShakeReceipt:
    nonce = sha256(f"{sender.label}|{receiver.label}|{purpose}|{epoch}".encode()).hexdigest()
    context_commitment = purpose_commitment(
        purpose=purpose,
        epoch=epoch,
        local_secret=sender.secret,
        quantized_value=context.quantized(),
        nonce=nonce,
    )
    sender_pid = sender.pseudonym(purpose=purpose, epoch=epoch, coarse_cell=context.coarse_cell)
    receiver_pid = receiver.pseudonym(purpose=purpose, epoch=epoch, coarse_cell=context.coarse_cell)
    payload = _base_payload(
        purpose=purpose,
        epoch=epoch,
        amount=amount,
        coarse_cell=context.coarse_cell,
        time_bucket=context.time_bucket,
        sender_pid=sender_pid,
        receiver_pid=receiver_pid,
        context_commitment=context_commitment,
    )
    event_id = _event_id(payload)
    payload_text = canonical_json({"event_id": event_id, **payload})

    receipts: list[WitnessReceipt] = []
    for witness in witnesses:
        witness_pid = witness.pseudonym(
            purpose=f"{purpose}:witness",
            epoch=epoch,
            coarse_cell=context.coarse_cell,
        )
        witness_nullifier = nullifier(
            purpose=f"{purpose}:witness",
            event_id=event_id,
            epoch=epoch,
            secret=witness.secret,
        )
        independent = 0.15 if witness.person_cluster in {sender.person_cluster, receiver.person_cluster} else 1.0
        witness_payload = canonical_json(
            {
                "event_id": event_id,
                "witness_pid": witness_pid,
                "witness_nullifier": witness_nullifier,
                "context_commitment": context_commitment,
                "independence": round(independent, 3),
            }
        )
        receipts.append(
            WitnessReceipt(
                witness_pseudonym=witness_pid,
                witness_nullifier=witness_nullifier,
                context_commitment=context_commitment,
                independence_score=independent,
                signature=sign_hmac(witness.secret, witness_payload),
            )
        )

    return ShakeReceipt(
        event_id=event_id,
        purpose=purpose,
        epoch=epoch,
        sender_pseudonym=sender_pid,
        receiver_pseudonym=receiver_pid,
        sender_nullifier=nullifier(purpose=purpose, event_id=event_id, epoch=epoch, secret=sender.secret),
        receiver_nullifier=nullifier(purpose=purpose, event_id=event_id, epoch=epoch, secret=receiver.secret),
        context_commitment=context_commitment,
        sender_signature=sign_hmac(sender.secret, payload_text),
        receiver_signature=sign_hmac(receiver.secret, payload_text),
        witnesses=tuple(receipts),
    )


@dataclass(frozen=True)
class ProofVerification:
    accepted: bool
    score: float
    effective_witnesses: float
    reasons: tuple[str, ...]


def verify_shake_receipt(
    *,
    receipt: ShakeReceipt,
    sender: Device,
    receiver: Device,
    witnesses: Iterable[Device],
    context: LocalContext,
    amount: float,
    policy: PrivacyPolicy | None = None,
    min_effective_witnesses: float = 2.5,
) -> ProofVerification:
    policy = policy or PrivacyPolicy()
    reasons: list[str] = []

    privacy_violations = policy.validate_public_fields(receipt.public_fields())
    reasons.extend(privacy_violations)

    if context.k_anonymity < policy.min_k_anonymity:
        reasons.append(f"k-anonymity too small: {context.k_anonymity} < {policy.min_k_anonymity}")

    expected_sender_pid = sender.pseudonym(
        purpose=receipt.purpose,
        epoch=receipt.epoch,
        coarse_cell=context.coarse_cell,
    )
    expected_receiver_pid = receiver.pseudonym(
        purpose=receipt.purpose,
        epoch=receipt.epoch,
        coarse_cell=context.coarse_cell,
    )
    if receipt.sender_pseudonym != expected_sender_pid:
        reasons.append("sender pseudonym mismatch")
    if receipt.receiver_pseudonym != expected_receiver_pid:
        reasons.append("receiver pseudonym mismatch")

    payload = _base_payload(
        purpose=receipt.purpose,
        epoch=receipt.epoch,
        amount=amount,
        coarse_cell=context.coarse_cell,
        time_bucket=context.time_bucket,
        sender_pid=receipt.sender_pseudonym,
        receiver_pid=receipt.receiver_pseudonym,
        context_commitment=receipt.context_commitment,
    )
    expected_event_id = _event_id(payload)
    if receipt.event_id != expected_event_id:
        reasons.append("event id mismatch")

    payload_text = canonical_json({"event_id": receipt.event_id, **payload})
    if not verify_hmac(sender.secret, payload_text, receipt.sender_signature):
        reasons.append("sender signature invalid")
    if not verify_hmac(receiver.secret, payload_text, receipt.receiver_signature):
        reasons.append("receiver signature invalid")

    witness_map = {
        witness.pseudonym(
            purpose=f"{receipt.purpose}:witness",
            epoch=receipt.epoch,
            coarse_cell=context.coarse_cell,
        ): witness
        for witness in witnesses
    }
    seen_nullifiers: set[str] = set()
    effective = 0.0
    for witness_receipt in receipt.witnesses:
        if witness_receipt.witness_nullifier in seen_nullifiers:
            reasons.append("duplicate witness nullifier")
            continue
        seen_nullifiers.add(witness_receipt.witness_nullifier)

        witness = witness_map.get(witness_receipt.witness_pseudonym)
        if witness is None:
            reasons.append("unknown witness pseudonym")
            continue

        witness_payload = canonical_json(
            {
                "event_id": receipt.event_id,
                "witness_pid": witness_receipt.witness_pseudonym,
                "witness_nullifier": witness_receipt.witness_nullifier,
                "context_commitment": receipt.context_commitment,
                "independence": round(witness_receipt.independence_score, 3),
            }
        )
        if not verify_hmac(witness.secret, witness_payload, witness_receipt.signature):
            reasons.append("witness signature invalid")
            continue
        effective += max(0.0, min(1.0, witness_receipt.independence_score))

    context_score = min(1.0, context.rf_entropy_bucket / 5.0) * max(0.0, min(1.0, context.location_consistency))
    score = effective + context_score
    if effective < min_effective_witnesses:
        reasons.append(f"effective witnesses too low: {effective:.2f} < {min_effective_witnesses:.2f}")

    return ProofVerification(
        accepted=not reasons,
        score=score,
        effective_witnesses=effective,
        reasons=tuple(reasons),
    )

