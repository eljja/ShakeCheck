from __future__ import annotations

import unittest

from shakecheck_sdk import (
    ActionPurpose,
    DeviceBinding,
    LocalContextSummary,
    PhysicalAssurance,
    SDKDevice,
    ShakeIntent,
    create_proof_receipt,
    verify_proof_receipt,
)


class SDKReceiptTests(unittest.TestCase):
    def _devices(self) -> tuple[SDKDevice, SDKDevice, tuple[SDKDevice, ...]]:
        sender = SDKDevice(DeviceBinding("sender", "cluster-a", 0.9), secret=b"s" * 32)
        receiver = SDKDevice(DeviceBinding("receiver", "cluster-b", 0.8), secret=b"r" * 32)
        witnesses = (
            SDKDevice(DeviceBinding("w1", "cluster-c", 0.7), secret=b"1" * 32),
            SDKDevice(DeviceBinding("w2", "cluster-d", 0.7), secret=b"2" * 32),
            SDKDevice(DeviceBinding("w3", "cluster-e", 0.7), secret=b"3" * 32),
        )
        return sender, receiver, witnesses

    def _strong_context(self, *, k: int = 50) -> LocalContextSummary:
        return LocalContextSummary(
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
        )

    def test_create_and_verify_receipt(self) -> None:
        sender, receiver, witnesses = self._devices()
        context = self._strong_context()
        intent = ShakeIntent(ActionPurpose.PAYMENT, 12.0, 0.1, "epoch")
        receipt = create_proof_receipt(
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            intent=intent,
        )
        result = verify_proof_receipt(
            receipt=receipt,
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
        )
        self.assertTrue(result.accepted, result.reasons)
        self.assertTrue(receipt.public_payload()["accepted"])

    def test_receipt_rejects_low_k_anonymity(self) -> None:
        sender, receiver, witnesses = self._devices()
        context = self._strong_context(k=3)
        intent = ShakeIntent(ActionPurpose.AUTH, 0.0, 0.1, "epoch")
        receipt = create_proof_receipt(
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            intent=intent,
        )
        self.assertFalse(receipt.evaluation.accepted)
        self.assertTrue(any("k-anonymity" in reason for reason in receipt.evaluation.reasons))


if __name__ == "__main__":
    unittest.main()
