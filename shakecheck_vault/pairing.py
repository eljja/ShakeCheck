"""PC Vault mobile device pairing prototype."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field

from shakecheck_sdk import DeviceBinding

from .policy import VaultDecision, VaultPolicy, VaultStatus


@dataclass(frozen=True)
class PairingChallenge:
    challenge_id: str
    vault_pseudonym: str
    created_at_seconds: int
    expires_at_seconds: int
    nonce: str

    def payload(self) -> str:
        return json.dumps(
            {
                "challenge_id": self.challenge_id,
                "vault_pseudonym": self.vault_pseudonym,
                "created_at_seconds": self.created_at_seconds,
                "expires_at_seconds": self.expires_at_seconds,
                "nonce": self.nonce,
            },
            sort_keys=True,
            separators=(",", ":"),
        )


@dataclass(frozen=True)
class PairingResponse:
    challenge_id: str
    device_binding: DeviceBinding
    device_ephemeral_public: str
    user_confirmed: bool
    signature: str


@dataclass(frozen=True)
class PairingResult:
    decision: VaultDecision
    device_binding: DeviceBinding | None


@dataclass(frozen=True)
class VaultPairingSession:
    vault_secret: bytes = field(default_factory=lambda: secrets.token_bytes(32))
    challenge_ttl_seconds: int = 300

    def create_challenge(self, *, now_seconds: int) -> PairingChallenge:
        nonce = secrets.token_hex(16)
        vault_pseudonym = hmac.new(self.vault_secret, f"vault:{now_seconds}".encode(), hashlib.sha256).hexdigest()
        challenge_id = hashlib.sha256(f"{vault_pseudonym}:{nonce}".encode()).hexdigest()
        return PairingChallenge(
            challenge_id=challenge_id,
            vault_pseudonym=vault_pseudonym,
            created_at_seconds=now_seconds,
            expires_at_seconds=now_seconds + self.challenge_ttl_seconds,
            nonce=nonce,
        )

    def sign_device_response(
        self,
        *,
        challenge: PairingChallenge,
        binding: DeviceBinding,
        device_secret: bytes,
        user_confirmed: bool,
    ) -> PairingResponse:
        payload = _response_payload(
            challenge_id=challenge.challenge_id,
            binding=binding,
            device_ephemeral_public=_device_ephemeral_public(device_secret, challenge),
            user_confirmed=user_confirmed,
        )
        return PairingResponse(
            challenge_id=challenge.challenge_id,
            device_binding=binding,
            device_ephemeral_public=_device_ephemeral_public(device_secret, challenge),
            user_confirmed=user_confirmed,
            signature=hmac.new(device_secret, payload.encode(), hashlib.sha256).hexdigest(),
        )


def evaluate_pairing_response(
    *,
    challenge: PairingChallenge,
    response: PairingResponse,
    device_secret: bytes,
    now_seconds: int,
    policy: VaultPolicy,
) -> PairingResult:
    reasons: list[str] = []
    if policy.frozen:
        reasons.append("vault is frozen")
        return PairingResult(VaultDecision(VaultStatus.FROZEN, challenge.challenge_id, None, tuple(reasons)), None)

    if now_seconds > challenge.expires_at_seconds:
        reasons.append("pairing challenge expired")
        return PairingResult(VaultDecision(VaultStatus.REJECTED, challenge.challenge_id, None, tuple(reasons)), None)

    if response.challenge_id != challenge.challenge_id:
        reasons.append("challenge mismatch")
        return PairingResult(VaultDecision(VaultStatus.REJECTED, challenge.challenge_id, None, tuple(reasons)), None)

    response.device_binding.validate()
    expected_public = _device_ephemeral_public(device_secret, challenge)
    if response.device_ephemeral_public != expected_public:
        reasons.append("device ephemeral public mismatch")

    payload = _response_payload(
        challenge_id=response.challenge_id,
        binding=response.device_binding,
        device_ephemeral_public=response.device_ephemeral_public,
        user_confirmed=response.user_confirmed,
    )
    expected_sig = hmac.new(device_secret, payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_sig, response.signature):
        reasons.append("device signature invalid")

    if reasons:
        return PairingResult(VaultDecision(VaultStatus.REJECTED, challenge.challenge_id, None, tuple(reasons)), None)

    if not response.user_confirmed:
        reasons.append("user confirmation required")
        return PairingResult(
            VaultDecision(VaultStatus.REQUIRES_USER_CONFIRMATION, challenge.challenge_id, None, tuple(reasons)),
            None,
        )

    reasons.append("device registration requires delay")
    return PairingResult(
        VaultDecision(
            VaultStatus.REQUIRES_DELAY,
            challenge.challenge_id,
            now_seconds + policy.recovery_delay_seconds,
            tuple(reasons),
        ),
        response.device_binding,
    )


def _device_ephemeral_public(device_secret: bytes, challenge: PairingChallenge) -> str:
    return hmac.new(device_secret, challenge.payload().encode(), hashlib.sha256).hexdigest()


def _response_payload(
    *,
    challenge_id: str,
    binding: DeviceBinding,
    device_ephemeral_public: str,
    user_confirmed: bool,
) -> str:
    return json.dumps(
        {
            "challenge_id": challenge_id,
            "device_label": binding.device_label,
            "person_cluster_hint": binding.person_cluster_hint,
            "trust_score": binding.trust_score,
            "revoked": binding.revoked,
            "device_ephemeral_public": device_ephemeral_public,
            "user_confirmed": user_confirmed,
        },
        sort_keys=True,
        separators=(",", ":"),
    )

