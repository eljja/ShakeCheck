"""Active encounter challenge contracts for relay-resistant local proof."""

from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass

from .beacon import _assert_public_safe


@dataclass(frozen=True)
class EncounterChallenge:
    protocol_version: str
    epoch_id: str
    initiator_pseudonym: str
    responder_pseudonym: str
    nonce: str
    issued_at_ms: int
    expires_at_ms: int
    max_round_trip_ms: int = 750

    def validate(self) -> None:
        if self.protocol_version != "shakecheck-challenge-v0":
            raise ValueError("unsupported challenge protocol")
        if not self.epoch_id:
            raise ValueError("epoch_id is required")
        if len(self.initiator_pseudonym) < 16 or len(self.responder_pseudonym) < 16:
            raise ValueError("pseudonyms are too short")
        if not _is_hex(self.initiator_pseudonym) or not _is_hex(self.responder_pseudonym):
            raise ValueError("pseudonyms must be hex")
        if len(self.nonce) < 32 or not _is_hex(self.nonce):
            raise ValueError("nonce must be at least 16 bytes of hex")
        if self.expires_at_ms <= self.issued_at_ms:
            raise ValueError("expires_at_ms must be after issued_at_ms")
        if not 100 <= self.max_round_trip_ms <= 10_000:
            raise ValueError("max_round_trip_ms must be between 100 and 10000")
        _assert_public_safe(self.protocol_version)
        _assert_public_safe(self.epoch_id)
        _assert_public_safe(self.initiator_pseudonym)
        _assert_public_safe(self.responder_pseudonym)

    def public_payload(self) -> dict[str, object]:
        self.validate()
        return {
            "protocol_version": self.protocol_version,
            "epoch_id": self.epoch_id,
            "initiator_pseudonym": self.initiator_pseudonym,
            "responder_pseudonym": self.responder_pseudonym,
            "nonce": self.nonce,
            "issued_at_ms": self.issued_at_ms,
            "expires_at_ms": self.expires_at_ms,
            "max_round_trip_ms": self.max_round_trip_ms,
        }


@dataclass(frozen=True)
class EncounterChallengeResponse:
    protocol_version: str
    challenge_nonce: str
    responder_pseudonym: str
    response_mac: str
    responded_at_ms: int

    def validate(self) -> None:
        if self.protocol_version != "shakecheck-challenge-response-v0":
            raise ValueError("unsupported challenge response protocol")
        if len(self.challenge_nonce) < 32 or not _is_hex(self.challenge_nonce):
            raise ValueError("challenge_nonce must be at least 16 bytes of hex")
        if len(self.responder_pseudonym) < 16 or not _is_hex(self.responder_pseudonym):
            raise ValueError("responder_pseudonym must be hex")
        if len(self.response_mac) != 64 or not _is_hex(self.response_mac):
            raise ValueError("response_mac must be sha256 hex")
        _assert_public_safe(self.protocol_version)
        _assert_public_safe(self.responder_pseudonym)

    def public_payload(self) -> dict[str, object]:
        self.validate()
        return {
            "protocol_version": self.protocol_version,
            "challenge_nonce": self.challenge_nonce,
            "responder_pseudonym": self.responder_pseudonym,
            "response_mac": self.response_mac,
            "responded_at_ms": self.responded_at_ms,
        }


@dataclass(frozen=True)
class EncounterChallengeReceipt:
    challenge: EncounterChallenge
    response: EncounterChallengeResponse
    round_trip_ms: int
    accepted: bool
    reason: str

    def public_payload(self) -> dict[str, object]:
        _assert_public_safe(self.reason)
        return {
            "challenge": self.challenge.public_payload(),
            "response": self.response.public_payload(),
            "round_trip_ms": self.round_trip_ms,
            "accepted": self.accepted,
            "reason": self.reason,
        }


def create_encounter_challenge(
    *,
    epoch_id: str,
    initiator_pseudonym: str,
    responder_pseudonym: str,
    issued_at_ms: int,
    ttl_ms: int = 2_000,
    max_round_trip_ms: int = 750,
    nonce_bytes: int = 16,
) -> EncounterChallenge:
    if not 16 <= nonce_bytes <= 32:
        raise ValueError("nonce_bytes must be between 16 and 32")
    challenge = EncounterChallenge(
        protocol_version="shakecheck-challenge-v0",
        epoch_id=epoch_id,
        initiator_pseudonym=initiator_pseudonym,
        responder_pseudonym=responder_pseudonym,
        nonce=os.urandom(nonce_bytes).hex(),
        issued_at_ms=issued_at_ms,
        expires_at_ms=issued_at_ms + ttl_ms,
        max_round_trip_ms=max_round_trip_ms,
    )
    challenge.validate()
    return challenge


def respond_to_encounter_challenge(
    challenge: EncounterChallenge,
    *,
    session_secret: bytes,
    responded_at_ms: int,
) -> EncounterChallengeResponse:
    challenge.validate()
    if len(session_secret) < 16:
        raise ValueError("session_secret must be at least 16 bytes")
    response = EncounterChallengeResponse(
        protocol_version="shakecheck-challenge-response-v0",
        challenge_nonce=challenge.nonce,
        responder_pseudonym=challenge.responder_pseudonym,
        response_mac=_challenge_mac(challenge, session_secret),
        responded_at_ms=responded_at_ms,
    )
    response.validate()
    return response


def verify_encounter_challenge_response(
    challenge: EncounterChallenge,
    response: EncounterChallengeResponse,
    *,
    session_secret: bytes,
    observed_at_ms: int,
) -> EncounterChallengeReceipt:
    challenge.validate()
    response.validate()
    round_trip_ms = observed_at_ms - challenge.issued_at_ms
    if observed_at_ms > challenge.expires_at_ms:
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "expired")
    if round_trip_ms < 0:
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "clock_inconsistent")
    if round_trip_ms > challenge.max_round_trip_ms:
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "round_trip_too_slow")
    if response.challenge_nonce != challenge.nonce:
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "nonce_mismatch")
    if response.responder_pseudonym != challenge.responder_pseudonym:
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "responder_mismatch")
    expected = _challenge_mac(challenge, session_secret)
    if not hmac.compare_digest(expected, response.response_mac):
        return EncounterChallengeReceipt(challenge, response, round_trip_ms, False, "mac_mismatch")
    return EncounterChallengeReceipt(challenge, response, round_trip_ms, True, "accepted")


def _challenge_mac(challenge: EncounterChallenge, session_secret: bytes) -> str:
    message = "|".join(
        (
            challenge.protocol_version,
            challenge.epoch_id,
            challenge.initiator_pseudonym,
            challenge.responder_pseudonym,
            challenge.nonce,
        )
    ).encode("utf-8")
    return hmac.new(session_secret, message, hashlib.sha256).hexdigest()


def _is_hex(value: str) -> bool:
    try:
        bytes.fromhex(value)
    except ValueError:
        return False
    return len(value) % 2 == 0
