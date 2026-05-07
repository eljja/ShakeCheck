from __future__ import annotations

import unittest

from shakecheck_sim.local_proof import Device, LocalContext, create_shake_receipt, verify_shake_receipt
from shakecheck_sim.privacy import PrivacyPolicy, purpose_commitment, rotating_pseudonym


class PrivacyAndProofTests(unittest.TestCase):
    def test_purpose_commitments_are_not_linkable_across_purposes(self) -> None:
        secret = b"x" * 32
        login = purpose_commitment(
            purpose="login",
            epoch="e1",
            local_secret=secret,
            quantized_value="cell:a|time:t",
            nonce="n",
        )
        payment = purpose_commitment(
            purpose="payment",
            epoch="e1",
            local_secret=secret,
            quantized_value="cell:a|time:t",
            nonce="n",
        )
        self.assertNotEqual(login, payment)

    def test_rotating_pseudonym_changes_by_epoch_and_cell(self) -> None:
        secret = b"y" * 32
        a = rotating_pseudonym(purpose="payment", epoch="e1", coarse_cell="c1", device_secret=secret)
        b = rotating_pseudonym(purpose="payment", epoch="e2", coarse_cell="c1", device_secret=secret)
        c = rotating_pseudonym(purpose="payment", epoch="e1", coarse_cell="c2", device_secret=secret)
        self.assertNotEqual(a, b)
        self.assertNotEqual(a, c)

    def test_local_proof_accepts_independent_witnesses(self) -> None:
        sender = Device("s", "a")
        receiver = Device("r", "b")
        witnesses = [Device("w1", "c"), Device("w2", "d"), Device("w3", "e")]
        context = LocalContext("cell", "time", 5, 0.9, 50)
        receipt = create_shake_receipt(
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            purpose="payment",
            epoch="e1",
            amount=10.0,
        )
        result = verify_shake_receipt(
            receipt=receipt,
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            amount=10.0,
        )
        self.assertTrue(result.accepted, result.reasons)
        self.assertGreaterEqual(result.effective_witnesses, 3.0)

    def test_local_proof_rejects_low_k_anonymity(self) -> None:
        sender = Device("s", "a")
        receiver = Device("r", "b")
        witnesses = [Device("w1", "c"), Device("w2", "d"), Device("w3", "e")]
        context = LocalContext("cell", "time", 5, 0.9, 5)
        receipt = create_shake_receipt(
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            purpose="payment",
            epoch="e1",
            amount=10.0,
        )
        result = verify_shake_receipt(
            receipt=receipt,
            sender=sender,
            receiver=receiver,
            witnesses=witnesses,
            context=context,
            amount=10.0,
            policy=PrivacyPolicy(min_k_anonymity=20),
        )
        self.assertFalse(result.accepted)
        self.assertTrue(any("k-anonymity" in reason for reason in result.reasons))


if __name__ == "__main__":
    unittest.main()

