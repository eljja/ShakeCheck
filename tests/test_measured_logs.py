from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from shakecheck_sim.measured_logs import (
    built_in_sensor_rows,
    evaluate_observed_sessions,
    load_sensor_csv,
    recommend_instant_threshold,
    render_sensor_calibration_report,
    stratify_sensor_risk,
    summarize_sensor_calibration,
    sweep_instant_thresholds,
    wilson_interval,
    worst_stratified_risk,
    zero_observation_sample_size,
)


class MeasuredLogsTests(unittest.TestCase):
    def test_built_in_rows_have_honest_and_relay_sessions(self) -> None:
        results = evaluate_observed_sessions(built_in_sensor_rows())
        summary = summarize_sensor_calibration(results)

        self.assertGreaterEqual(summary.honest_sessions, 1)
        self.assertGreaterEqual(summary.relay_sessions, 1)
        self.assertLess(summary.avg_relay_score, summary.avg_honest_score)

    def test_load_sensor_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sensor.csv"
            path.write_text(
                "session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge\n"
                "s1,honest,2.0,2.1,-64.0,19.0,true\n"
                "s1,honest,2.0,2.1,-65.0,20.0,true\n",
                encoding="utf-8",
            )

            rows = load_sensor_csv(path)

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0].session_id, "s1")
        self.assertTrue(rows[0].active_challenge)
        self.assertEqual(rows[0].environment_group, "default")

    def test_load_sensor_csv_accepts_optional_environment_group(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sensor.csv"
            path.write_text(
                "session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge,environment_group\n"
                "s1,honest,2.0,2.1,-64.0,19.0,true,indoor\n",
                encoding="utf-8",
            )

            rows = load_sensor_csv(path)

        self.assertEqual(rows[0].environment_group, "indoor")

    def test_report_documents_privacy_safe_schema(self) -> None:
        report = render_sensor_calibration_report()

        self.assertIn("Sensor Calibration", report)
        self.assertIn("raw device id", report)
        self.assertIn("false accept rate", report)
        self.assertIn("Threshold sweep", report)
        self.assertIn("Sample size guardrail", report)
        self.assertIn("Stratified risk", report)
        self.assertIn("95% CI", report)

    def test_threshold_sweep_recommends_bounded_threshold(self) -> None:
        results = evaluate_observed_sessions(built_in_sensor_rows())
        evaluations = sweep_instant_thresholds(results)
        recommended = recommend_instant_threshold(results)

        self.assertGreater(len(evaluations), 1)
        self.assertGreaterEqual(recommended.threshold, 0.60)
        self.assertLessEqual(recommended.threshold, 0.90)
        self.assertEqual(recommended.false_accept_rate, 0.0)

    def test_wilson_interval_keeps_zero_observations_uncertain(self) -> None:
        interval = wilson_interval(0, 2)

        self.assertEqual(interval.observed, 0.0)
        self.assertGreater(interval.upper, 0.0)

    def test_zero_observation_sample_size_grows_for_stricter_targets(self) -> None:
        loose = zero_observation_sample_size(target_upper_rate=0.05)
        strict = zero_observation_sample_size(target_upper_rate=0.01)

        self.assertGreater(strict, loose)

    def test_stratified_risk_reports_worst_environment_group(self) -> None:
        results = evaluate_observed_sessions(built_in_sensor_rows())
        strata = stratify_sensor_risk(results)
        worst = worst_stratified_risk(results)

        self.assertGreaterEqual(len(strata), 2)
        self.assertIsNotNone(worst)
        self.assertIn(worst.environment_group, {item.environment_group for item in strata})


if __name__ == "__main__":
    unittest.main()
