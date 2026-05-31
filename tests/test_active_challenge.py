from __future__ import annotations

import json
import unittest

from shakecheck_sdk import (
    create_encounter_challenge,
    respond_to_encounter_challenge,
    verify_encounter_challenge_response,
)


class ActiveChallengeTests(unittest.TestCase):
    def test_valid_challenge_response_is_accepted(self) -> None:
        challenge = create_encounter_challenge(
            epoch_id="epoch-1",
            initiator_pseudonym="a" * 32,
            responder_pseudonym="b" * 32,
            issued_at_ms=1_000,
            ttl_ms=2_000,
            max_round_trip_ms=750,
        )
        response = respond_to_encounter_challenge(
            challenge,
            session_secret=b"encounter-session-secret",
            responded_at_ms=1_120,
        )
        receipt = verify_encounter_challenge_response(
            challenge,
            response,
            session_secret=b"encounter-session-secret",
            observed_at_ms=1_180,
        )

        self.assertTrue(receipt.accepted)
        self.assertEqual(receipt.reason, "accepted")
        self.assertEqual(receipt.round_trip_ms, 180)

    def test_slow_response_is_rejected(self) -> None:
        challenge = create_encounter_challenge(
            epoch_id="epoch-1",
            initiator_pseudonym="a" * 32,
            responder_pseudonym="b" * 32,
            issued_at_ms=1_000,
            ttl_ms=5_000,
            max_round_trip_ms=300,
        )
        response = respond_to_encounter_challenge(
            challenge,
            session_secret=b"encounter-session-secret",
            responded_at_ms=1_120,
        )
        receipt = verify_encounter_challenge_response(
            challenge,
            response,
            session_secret=b"encounter-session-secret",
            observed_at_ms=1_450,
        )

        self.assertFalse(receipt.accepted)
        self.assertEqual(receipt.reason, "round_trip_too_slow")

    def test_wrong_secret_is_rejected(self) -> None:
        challenge = create_encounter_challenge(
            epoch_id="epoch-1",
            initiator_pseudonym="a" * 32,
            responder_pseudonym="b" * 32,
            issued_at_ms=1_000,
        )
        response = respond_to_encounter_challenge(
            challenge,
            session_secret=b"encounter-session-secret",
            responded_at_ms=1_100,
        )
        receipt = verify_encounter_challenge_response(
            challenge,
            response,
            session_secret=b"wrong-session-secret",
            observed_at_ms=1_140,
        )

        self.assertFalse(receipt.accepted)
        self.assertEqual(receipt.reason, "mac_mismatch")

    def test_public_payload_has_no_raw_markers(self) -> None:
        challenge = create_encounter_challenge(
            epoch_id="epoch-1",
            initiator_pseudonym="a" * 32,
            responder_pseudonym="b" * 32,
            issued_at_ms=1_000,
        )
        response = respond_to_encounter_challenge(
            challenge,
            session_secret=b"encounter-session-secret",
            responded_at_ms=1_100,
        )
        receipt = verify_encounter_challenge_response(
            challenge,
            response,
            session_secret=b"encounter-session-secret",
            observed_at_ms=1_140,
        )
        encoded = json.dumps(receipt.public_payload(), sort_keys=True)

        self.assertNotIn("raw_gps", encoded)
        self.assertNotIn("raw_ble", encoded)
        self.assertNotIn("mac_address", encoded)
        self.assertNotIn("social_graph", encoded)


if __name__ == "__main__":
    unittest.main()
