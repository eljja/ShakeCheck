from __future__ import annotations

import unittest

from shakecheck_sim.monte_carlo import render_monte_carlo_report, run_monte_carlo
from shakecheck_sim.scenarios import SCENARIOS


class MonteCarloTests(unittest.TestCase):
    def test_monte_carlo_returns_one_summary_per_scenario(self) -> None:
        summaries = run_monte_carlo(scenarios=SCENARIOS[:3], runs=5, seed=1)
        self.assertEqual(len(summaries), 3)
        self.assertTrue(all(summary.runs == 5 for summary in summaries))

    def test_monte_carlo_report_contains_interpretation(self) -> None:
        report = render_monte_carlo_report(runs=3, seed=1)
        self.assertIn("ShakeCheck Monte Carlo", report)
        self.assertIn("평균 auth margin", report)
        self.assertIn("평균 physical", report)


if __name__ == "__main__":
    unittest.main()
