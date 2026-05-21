from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from shakecheck_sim.cli import main
from shakecheck_sim.gui import build_gui_payload, render_simulator_gui


class SimulatorGUITests(unittest.TestCase):
    def test_gui_payload_contains_events_and_profiles(self) -> None:
        payload = build_gui_payload(seed=3, runs=2)
        self.assertEqual(payload["runs"], 2)
        self.assertGreater(len(payload["events"]), 0)
        self.assertGreater(len(payload["campaigns"]), 1)
        self.assertGreater(len(payload["campaign_metrics"]), 1)
        self.assertIn("android_foreground", payload["profiles"])
        first = payload["events"][0]
        self.assertIn("campaign", first)
        self.assertIn("physical_assurance", first)
        self.assertIn("platform_profile", first)

    def test_render_gui_embeds_payload_and_controls(self) -> None:
        html = render_simulator_gui(seed=3, runs=1)
        self.assertIn("ShakeCheck Simulator GUI", html)
        self.assertIn("Synthetic campaign", html)
        self.assertIn("Campaign Matrix", html)
        self.assertIn("Policy Lab", html)
        self.assertIn("Policy preset", html)
        self.assertIn("Policy Blockers", html)
        self.assertIn("Preset Sensitivity", html)
        self.assertIn("Policy pass", html)
        self.assertIn("Scenario Stability", html)
        self.assertIn("Scenario Campaign Compare", html)
        self.assertIn("Export visible CSV", html)
        self.assertIn("Export visible JSON", html)
        self.assertIn("Copy share link", html)
        self.assertIn("Minimum physical assurance", html)
        self.assertIn("android_foreground", html)
        self.assertNotIn("__SHAKECHECK_PAYLOAD__", html)

    def test_cli_gui_writes_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "gui.html"
            stream = io.StringIO()
            with redirect_stdout(stream):
                code = main(["gui", "--seed", "4", "--runs", "1", "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertTrue(out.exists())
            self.assertIn("ShakeCheck Simulator GUI", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
