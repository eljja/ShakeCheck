from __future__ import annotations

import random
import unittest

from shakecheck_sim.sensor_physics import PhysicalProbe, evaluate_physical_probe


class SensorPhysicsTests(unittest.TestCase):
    def test_honest_short_range_active_probe_is_accepted(self) -> None:
        result = evaluate_physical_probe(
            PhysicalProbe(
                true_distance_m=2.0,
                claimed_distance_m=2.2,
                relay_extra_latency_ms=0.0,
                sample_count=16,
                active_challenge=True,
            ),
            rng=random.Random(7),
        )

        self.assertEqual(result.verdict, "PHYSICAL_OK")
        self.assertGreaterEqual(result.relay_resistance, 0.72)

    def test_relay_probe_is_rejected(self) -> None:
        result = evaluate_physical_probe(
            PhysicalProbe(
                true_distance_m=50.0,
                claimed_distance_m=2.0,
                relay_extra_latency_ms=180.0,
                sample_count=16,
                active_challenge=True,
            ),
            rng=random.Random(8),
        )

        self.assertEqual(result.verdict, "PHYSICAL_REJECT")
        self.assertLess(result.relay_resistance, 0.50)


if __name__ == "__main__":
    unittest.main()
