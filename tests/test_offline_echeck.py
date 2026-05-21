from __future__ import annotations

import unittest

from shakecheck_sim.offline_echeck import (
    PhysicalEvidence,
    TEEWallet,
    clear_offline_echecks,
    make_conflicting_check,
)


class OfflineECheckTests(unittest.TestCase):
    def test_tee_issue_decrements_balance_and_increments_serial(self) -> None:
        wallet = TEEWallet("issuer", 50.0, 20.0, b"secret")
        next_wallet, check = wallet.issue_echeck(
            receiver_id="receiver",
            amount=12.5,
            issued_at=1,
            evidence=PhysicalEvidence(3, 0.7, 0.8, 0.4, 0.9),
        )

        self.assertEqual(check.serial, 1)
        self.assertEqual(next_wallet.counter, 1)
        self.assertAlmostEqual(next_wallet.offline_balance, 37.5)
        self.assertGreater(check.integrity_score, 0.7)

    def test_tee_rejects_spend_above_offline_balance(self) -> None:
        wallet = TEEWallet("issuer", 5.0, 20.0, b"secret")

        with self.assertRaises(ValueError):
            wallet.issue_echeck(
                receiver_id="receiver",
                amount=6.0,
                issued_at=1,
                evidence=PhysicalEvidence(1, 0.5, 0.5, 0.5, 0.5),
            )

    def test_clearing_accepts_dense_conflict_and_rejects_weaker_duplicate(self) -> None:
        wallet = TEEWallet("issuer", 50.0, 30.0, b"secret")
        _, honest = wallet.issue_echeck(
            receiver_id="real",
            amount=10.0,
            issued_at=1,
            evidence=PhysicalEvidence(5, 0.9, 0.9, 0.9, 0.9),
        )
        forged = make_conflicting_check(
            honest,
            receiver_id="colluder",
            evidence=PhysicalEvidence(0, 0.1, 0.1, 0.1, 0.1),
            attacker_secret=b"rollback",
        )

        decisions = clear_offline_echecks([forged, honest], issuer_bonds={"issuer": 30.0})
        by_receiver = {decision.check.receiver_id: decision for decision in decisions}

        self.assertEqual(by_receiver["real"].status, "ACCEPTED_CONFLICT_WINNER")
        self.assertEqual(by_receiver["colluder"].status, "REJECTED_DOUBLE_SPEND")
        self.assertGreater(by_receiver["real"].slashed_bond, 0)

    def test_close_conflict_is_disputed_not_auto_accepted(self) -> None:
        wallet = TEEWallet("issuer", 50.0, 30.0, b"secret")
        _, a = wallet.issue_echeck(
            receiver_id="a",
            amount=10.0,
            issued_at=1,
            evidence=PhysicalEvidence(3, 0.6, 0.6, 0.8, 0.7),
        )
        b = make_conflicting_check(
            a,
            receiver_id="b",
            evidence=PhysicalEvidence(3, 0.6, 0.6, 0.8, 0.7),
            attacker_secret=b"rollback",
        )

        decisions = clear_offline_echecks([a, b], issuer_bonds={"issuer": 30.0})

        self.assertTrue(all(decision.status == "DISPUTED" for decision in decisions))


if __name__ == "__main__":
    unittest.main()
