from __future__ import annotations

import unittest

from shakecheck_sim.feasibility import render_integrated_feasibility_report, run_integrated_feasibility


class IntegratedFeasibilityTests(unittest.TestCase):
    def test_integrated_feasibility_returns_bounded_rates(self) -> None:
        summary = run_integrated_feasibility(runs=20, seed=1)

        for value in (
            summary.offline_unique_accept_rate,
            summary.offline_conflict_auto_resolve_rate,
            summary.offline_conflict_dispute_rate,
            summary.blind_treasure_match_rate,
            summary.blind_treasure_false_reveal_rate,
            summary.sensor_honest_ok_rate,
            summary.sensor_relay_reject_rate,
        ):
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 1.0)

    def test_integrated_report_contains_deployment_conditions(self) -> None:
        report = render_integrated_feasibility_report(runs=10, seed=1)

        self.assertIn("통합 가능성 검증", report)
        self.assertIn("TEE rollback safety", report)
        self.assertIn("Blind treasure", report)


if __name__ == "__main__":
    unittest.main()
