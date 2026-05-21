from __future__ import annotations

import unittest

from shakecheck_sdk import (
    ActionPurpose,
    DecisionStatus,
    DeviceBinding,
    LocalContextSummary,
    PhysicalAssurance,
    RiskPolicy,
    SDKDevice,
    ShakeIntent,
    create_proof_receipt,
    decide_receipt,
)


class SDKDecisionTests(unittest.TestCase):
    def _receipt(self, *, amount: float, purpose: ActionPurpose = ActionPurpose.PAYMENT, k: int = 50):
        sender = SDKDevice(DeviceBinding("sender", "a", 0.95), secret=b"s" * 32)
        receiver = SDKDevice(DeviceBinding("receiver", "b", 0.95), secret=b"r" * 32)
        witnesses = (
            SDKDevice(DeviceBinding("w1", "c", 0.8), secret=b"1" * 32),
            SDKDevice(DeviceBinding("w2", "d", 0.8), secret=b"2" * 32),
            SDKDevice(DeviceBinding("w3", "e", 0.8), secret=b"3" * 32),
        )
        return create_proof_receipt(
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=LocalContextSummary(
                "cell",
                "time",
                5,
                0.95,
                k,
                PhysicalAssurance(
                    relay_resistance=0.85,
                    cluster_confidence=0.80,
                    platform_reliability=0.85,
                    hardware_backed_key=True,
                    active_challenge=True,
                ),
            ),
            intent=ShakeIntent(purpose, amount, 0.1, "epoch"),
        )

    def test_small_payment_can_be_instant(self) -> None:
        decision = decide_receipt(self._receipt(amount=12.0))
        self.assertEqual(decision.status, DecisionStatus.INSTANT_OK)

    def test_high_value_payment_is_guarded_by_default(self) -> None:
        decision = decide_receipt(self._receipt(amount=1_000.0))
        self.assertEqual(decision.status, DecisionStatus.PENDING_OR_GUARDED)

    def test_institutional_payment_requires_external_flow(self) -> None:
        decision = decide_receipt(self._receipt(amount=20_000.0))
        self.assertEqual(decision.status, DecisionStatus.REJECT_OR_ESCROW)

    def test_low_privacy_context_is_not_instant(self) -> None:
        decision = decide_receipt(self._receipt(amount=12.0, k=3))
        self.assertNotEqual(decision.status, DecisionStatus.INSTANT_OK)

    def test_policy_can_require_more_witnesses(self) -> None:
        decision = decide_receipt(self._receipt(amount=12.0), policy=RiskPolicy(min_witnesses_for_instant=4))
        self.assertEqual(decision.status, DecisionStatus.PENDING_OR_GUARDED)


if __name__ == "__main__":
    unittest.main()
