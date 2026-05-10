"""Stable SDK data models."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ActionPurpose(StrEnum):
    PAYMENT = "payment"
    AUTH = "auth"
    MINING = "mining"
    RECOVERY = "recovery"
    NODE_SERVICE = "node_service"


class PaymentStatus(StrEnum):
    DRAFT = "draft"
    BILATERAL_SIGNED = "bilateral_signed"
    PENDING_EXTERNAL_RECOGNITION = "pending_external_recognition"
    GUARDED = "guarded"
    CAPTURED = "captured"
    SETTLED = "settled"
    EXPIRED = "expired"
    REJECTED = "rejected"


class DecisionStatus(StrEnum):
    INSTANT_OK = "instant_ok"
    PENDING_OR_GUARDED = "pending_or_guarded"
    REJECT_OR_ESCROW = "reject_or_escrow"
    MINING_OK = "mining_ok"
    MINING_LIMITED = "mining_limited"
    RECOVERY_GUARDED = "recovery_guarded"
    RECOVERY_REJECT = "recovery_reject"
    SERVICE_OK = "service_ok"
    SERVICE_LIMITED = "service_limited"


@dataclass(frozen=True)
class DeviceBinding:
    device_label: str
    person_cluster_hint: str
    trust_score: float
    revoked: bool = False

    def validate(self) -> None:
        if not self.device_label:
            raise ValueError("device_label is required")
        if not 0.0 <= self.trust_score <= 1.0:
            raise ValueError("trust_score must be between 0 and 1")


@dataclass(frozen=True)
class LocalContextSummary:
    coarse_cell: str
    time_bucket: str
    rf_entropy_bucket: int
    location_consistency: float
    k_anonymity: int

    def validate(self) -> None:
        if not self.coarse_cell:
            raise ValueError("coarse_cell is required")
        if not self.time_bucket:
            raise ValueError("time_bucket is required")
        if not 0 <= self.rf_entropy_bucket <= 5:
            raise ValueError("rf_entropy_bucket must be between 0 and 5")
        if not 0.0 <= self.location_consistency <= 1.0:
            raise ValueError("location_consistency must be between 0 and 1")
        if self.k_anonymity < 0:
            raise ValueError("k_anonymity must be non-negative")


@dataclass(frozen=True)
class ShakeIntent:
    purpose: ActionPurpose
    amount: float
    risk: float
    epoch: str

    def validate(self) -> None:
        if self.amount < 0:
            raise ValueError("amount must be non-negative")
        if not 0.0 <= self.risk <= 1.0:
            raise ValueError("risk must be between 0 and 1")
        if not self.epoch:
            raise ValueError("epoch is required")


@dataclass(frozen=True)
class AuthConfidence:
    device_continuity: float
    key_continuity: float
    context_continuity: float
    witness_continuity: float
    social_independence: float
    behavior_continuity: float
    theft_risk: float
    sybil_risk: float
    linkability_risk: float

    def score(self) -> float:
        positive = (
            self.device_continuity
            + self.key_continuity
            + self.context_continuity
            + self.witness_continuity
            + self.social_independence
            + self.behavior_continuity
        )
        negative = self.theft_risk + self.sybil_risk + self.linkability_risk
        return max(0.0, positive - negative)


@dataclass(frozen=True)
class PublicProofEnvelope:
    event_id: str
    purpose: ActionPurpose
    epoch: str
    rotating_pseudonym: str
    nullifier: str
    context_commitment: str
    score_bucket: str
    policy_version: str

    def validate_public_only(self) -> None:
        forbidden_markers = ("raw_", "gps", "bssid", "ssid", "mac", "social_edge", "behavior_trace")
        for field_name, value in self.__dict__.items():
            if any(marker in field_name.lower() for marker in forbidden_markers):
                raise ValueError(f"forbidden field name: {field_name}")
            if isinstance(value, str) and any(marker in value.lower() for marker in forbidden_markers):
                raise ValueError(f"forbidden public value in {field_name}")
