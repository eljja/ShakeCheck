from __future__ import annotations

import unittest

from shakecheck_sdk import RawObservation, assert_public_context_safe, summarize_observation
from shakecheck_sdk.platform import MockPlatformAdapter


class ContextSummaryTests(unittest.TestCase):
    def test_summarize_observation_buckets_raw_location(self) -> None:
        summary = summarize_observation(
            RawObservation(
                latitude=37.5665,
                longitude=126.9780,
                timestamp_seconds=1_768_000_123,
                rf_observation_count=40,
                distinct_vendor_count=7,
                signal_entropy=0.9,
                location_consistency=0.88,
                nearby_population_hint=80,
            )
        )
        self.assertTrue(summary.coarse_cell.startswith("cell:37.56:126.97"))
        self.assertTrue(summary.time_bucket.startswith("t:"))
        self.assertGreaterEqual(summary.rf_entropy_bucket, 4)

    def test_summarize_observation_carries_physical_assurance_hints(self) -> None:
        summary = summarize_observation(
            RawObservation(
                latitude=37.5665,
                longitude=126.9780,
                timestamp_seconds=1_768_000_123,
                rf_observation_count=40,
                distinct_vendor_count=7,
                signal_entropy=0.9,
                location_consistency=0.88,
                nearby_population_hint=80,
                relay_resistance_hint=0.7,
                cluster_confidence_hint=0.8,
                platform_reliability_hint=0.9,
                hardware_backed_key=True,
                active_challenge=True,
            )
        )
        self.assertIsNotNone(summary.physical_assurance)
        self.assertGreater(summary.physical_assurance.score(), 0.7)

    def test_public_context_guard_rejects_raw_keys(self) -> None:
        with self.assertRaises(ValueError):
            assert_public_context_safe({"raw_latitude": 37.5})

    def test_mock_platform_adapter_returns_summary_not_raw_observation(self) -> None:
        adapter = MockPlatformAdapter(
            RawObservation(
                latitude=37.0123,
                longitude=127.0456,
                timestamp_seconds=1000,
                rf_observation_count=10,
                distinct_vendor_count=3,
                signal_entropy=0.5,
                location_consistency=0.8,
                nearby_population_hint=30,
            )
        )
        context = adapter.collect_context()
        self.assertEqual(context.k_anonymity, 30)
        self.assertNotIn("37.0123", context.coarse_cell)
        self.assertNotIn("127.0456", context.coarse_cell)


if __name__ == "__main__":
    unittest.main()
