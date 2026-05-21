from __future__ import annotations

import random
import unittest

from shakecheck_sim.scenarios import REGIONS, Scenario
from shakecheck_sim.simulator import expected_ambient_devices, simulate_scenario
from shakecheck_sim.synthetic import PLATFORM_PROFILES, sample_synthetic_encounter


class SyntheticObservationTests(unittest.TestCase):
    def test_background_profile_is_less_reliable_than_foreground(self) -> None:
        self.assertLess(
            PLATFORM_PROFILES["ios_background"].scan_reliability,
            PLATFORM_PROFILES["ios_foreground"].scan_reliability,
        )

    def test_synthetic_encounter_is_deterministic_with_seed(self) -> None:
        scenario = Scenario(
            "synthetic",
            REGIONS["seoul_dense"],
            10.0,
            0.2,
            0.05,
            0.03,
            0.2,
            platform_profile="android_foreground",
        )
        a = sample_synthetic_encounter(
            scenario,
            rng=random.Random(5),
            expected_ambient_devices=expected_ambient_devices(scenario.region),
            sampled_signed_witnesses=4,
            novelty=0.9,
        )
        b = sample_synthetic_encounter(
            scenario,
            rng=random.Random(5),
            expected_ambient_devices=expected_ambient_devices(scenario.region),
            sampled_signed_witnesses=4,
            novelty=0.9,
        )
        self.assertEqual(a, b)
        self.assertGreaterEqual(a.physical_score, 0.0)
        self.assertLessEqual(a.physical_score, 1.0)

    def test_weak_background_assurance_blocks_instant_payment(self) -> None:
        scenario = Scenario(
            "weak background",
            REGIONS["global_average"],
            12.0,
            0.2,
            0.12,
            0.30,
            1.0,
            platform_profile="ios_background",
        )
        result = simulate_scenario(scenario, rng=random.Random(11))
        self.assertNotEqual(result.decision, "INSTANT_OK")
        self.assertTrue(any("physical assurance" in note for note in result.notes))


if __name__ == "__main__":
    unittest.main()
