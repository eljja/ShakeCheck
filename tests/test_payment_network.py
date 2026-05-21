from __future__ import annotations

import random
import unittest

from shakecheck_sim.payment_network import (
    PAYMENT_CASES,
    decide_payment,
    render_payment_readiness_report,
    run_payment_readiness,
)


class PaymentNetworkTests(unittest.TestCase):
    def test_urban_small_retail_can_instant_accept(self) -> None:
        case = next(item for item in PAYMENT_CASES if item.name == "urban_small_retail")
        decision = decide_payment(case, rng=random.Random(2))

        self.assertEqual(decision.status, "INSTANT_ACCEPTED")
        self.assertGreater(decision.instant_limit, decision.amount)

    def test_high_value_case_is_not_instant(self) -> None:
        case = next(item for item in PAYMENT_CASES if item.name == "high_value_person_to_person")
        decision = decide_payment(case, rng=random.Random(3))

        self.assertNotEqual(decision.status, "INSTANT_ACCEPTED")

    def test_relay_attack_is_not_instant(self) -> None:
        case = next(item for item in PAYMENT_CASES if item.name == "relay_attack_attempt")
        decision = decide_payment(case, rng=random.Random(4))

        self.assertNotEqual(decision.status, "INSTANT_ACCEPTED")

    def test_payment_readiness_runs_all_cases(self) -> None:
        decisions = run_payment_readiness(runs=3, seed=1)

        self.assertEqual(len(decisions), len(PAYMENT_CASES) * 3)

    def test_payment_readiness_report_contains_public_judgement(self) -> None:
        report = render_payment_readiness_report(runs=3, seed=1)

        self.assertIn("공개 결제망 Readiness", report)
        self.assertIn("제한된 파일럿", report)


if __name__ == "__main__":
    unittest.main()
