from __future__ import annotations

import unittest

from shakecheck_sim.scenarios import REGIONS, SCENARIOS
from shakecheck_sim.simulator import expected_ambient_devices, expected_signed_witnesses, simulate_many


class SimulatorTests(unittest.TestCase):
    def test_dense_region_has_more_witnesses_than_low_density_region(self) -> None:
        dense = expected_signed_witnesses(REGIONS["seoul_dense"])
        sparse = expected_signed_witnesses(REGIONS["us_midwest"])
        self.assertGreater(dense, sparse)

    def test_ambient_devices_exceed_signed_witnesses(self) -> None:
        for region in REGIONS.values():
            self.assertGreaterEqual(expected_ambient_devices(region), expected_signed_witnesses(region))

    def test_simulation_is_deterministic_with_seed(self) -> None:
        a = simulate_many(SCENARIOS, seed=7)
        b = simulate_many(SCENARIOS, seed=7)
        self.assertEqual(a, b)

    def test_scenarios_include_more_than_ten_cases(self) -> None:
        self.assertGreaterEqual(len(SCENARIOS), 10)


if __name__ == "__main__":
    unittest.main()

