from __future__ import annotations

import unittest

from shakecheck_sdk import (
    ActionPurpose,
    AuthConfidence,
    DeviceBinding,
    LocalContextSummary,
    PhysicalAssurance,
    PaymentStateMachine,
    PaymentStatus,
    PublicProofEnvelope,
    ShakeIntent,
    StateTransitionError,
)


class SDKModelTests(unittest.TestCase):
    def test_device_binding_validation(self) -> None:
        DeviceBinding("phone", "cluster-a", 0.7).validate()
        with self.assertRaises(ValueError):
            DeviceBinding("phone", "cluster-a", 1.7).validate()

    def test_local_context_summary_validation(self) -> None:
        LocalContextSummary("cell", "time", 5, 0.9, 30).validate()
        with self.assertRaises(ValueError):
            LocalContextSummary("cell", "time", 8, 0.9, 30).validate()

    def test_physical_assurance_validation_and_score(self) -> None:
        assurance = PhysicalAssurance(
            relay_resistance=0.8,
            cluster_confidence=0.7,
            platform_reliability=0.9,
            hardware_backed_key=True,
            active_challenge=True,
        )
        self.assertGreater(assurance.score(), 0.7)
        with self.assertRaises(ValueError):
            PhysicalAssurance(relay_resistance=1.2, cluster_confidence=0.7, platform_reliability=0.9).validate()
        with self.assertRaises(ValueError):
            PhysicalAssurance(
                relay_resistance=0.8,
                cluster_confidence=0.7,
                platform_reliability=0.9,
                observation_mode="raw_ble_lab",
            ).validate()

    def test_shake_intent_validation(self) -> None:
        ShakeIntent(ActionPurpose.PAYMENT, 10.0, 0.2, "2026-05-10").validate()
        with self.assertRaises(ValueError):
            ShakeIntent(ActionPurpose.PAYMENT, -1.0, 0.2, "2026-05-10").validate()

    def test_auth_confidence_score_subtracts_risk(self) -> None:
        confidence = AuthConfidence(1, 1, 1, 1, 1, 1, 0.5, 0.25, 0.25)
        self.assertEqual(confidence.score(), 5.0)

    def test_public_envelope_rejects_raw_markers(self) -> None:
        envelope = PublicProofEnvelope(
            event_id="event",
            purpose=ActionPurpose.AUTH,
            epoch="e",
            rotating_pseudonym="pid",
            nullifier="null",
            context_commitment="raw_gps_trace",
            score_bucket="high",
            policy_version="v1",
        )
        with self.assertRaises(ValueError):
            envelope.validate_public_only()

    def test_payment_state_machine_allows_pending_flow(self) -> None:
        machine = PaymentStateMachine()
        machine.transition(PaymentStatus.BILATERAL_SIGNED)
        machine.transition(PaymentStatus.PENDING_EXTERNAL_RECOGNITION)
        machine.transition(PaymentStatus.CAPTURED)
        machine.transition(PaymentStatus.SETTLED)
        self.assertTrue(machine.final)

    def test_payment_state_machine_rejects_invalid_final_jump(self) -> None:
        machine = PaymentStateMachine()
        with self.assertRaises(StateTransitionError):
            machine.transition(PaymentStatus.SETTLED)


if __name__ == "__main__":
    unittest.main()
