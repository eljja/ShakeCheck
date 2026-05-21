from __future__ import annotations

import unittest

from shakecheck_sim.calibration import (
    minimum_witnesses_for_target,
    platform_prior_sweep,
    quorum_sweep,
    region_witness_sweep,
)


class CalibrationTests(unittest.TestCase):
    def test_minimum_witnesses_increases_with_bad_probability(self) -> None:
        low_bad = minimum_witnesses_for_target(p_bad=0.03, target_p_fake=0.0001)
        high_bad = minimum_witnesses_for_target(p_bad=0.20, target_p_fake=0.0001)
        self.assertGreater(high_bad, low_bad)

    def test_quorum_sweep_has_rows(self) -> None:
        self.assertGreater(len(quorum_sweep()), 0)

    def test_region_sweep_classifies_regions(self) -> None:
        rows = region_witness_sweep()
        self.assertTrue(any(row.recommended_mode == "instant_candidate" for row in rows))
        self.assertTrue(any(row.recommended_mode == "pending_or_anchor_required" for row in rows))

    def test_platform_prior_sweep_has_background_limits(self) -> None:
        rows = platform_prior_sweep()
        self.assertTrue(any(row.profile == "ios_background" for row in rows))
        self.assertTrue(any(row.recommended_use == "background_only_not_instant" for row in rows))


if __name__ == "__main__":
    unittest.main()
