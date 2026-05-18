from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from shakecheck_sim.longrun import LongRunPaths, run_resumable_simulation
from shakecheck_sim.scenarios import SCENARIOS


class LongRunTests(unittest.TestCase):
    def test_longrun_checkpoint_resume_and_visualization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            first = run_resumable_simulation(
                total_runs=5,
                seed=10,
                state_dir=state_dir,
                report_every=100,
                stop_after=2,
                scenarios=SCENARIOS[:2],
            )
            self.assertEqual(first["completed_runs"], 2)
            second = run_resumable_simulation(
                total_runs=5,
                seed=10,
                state_dir=state_dir,
                report_every=100,
                scenarios=SCENARIOS[:2],
            )
            self.assertEqual(second["completed_runs"], 5)
            paths = LongRunPaths(state_dir)
            self.assertTrue(paths.checkpoint.exists())
            self.assertTrue(paths.events.exists())
            self.assertTrue(paths.progress_html.exists())
            self.assertIn("ShakeCheck Long Simulation", paths.progress_html.read_text(encoding="utf-8"))
            events = paths.events.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(events), 5 * 2)
            event = json.loads(events[0])
            self.assertIn("timestamp", event)
            self.assertIn("decision", event)


if __name__ == "__main__":
    unittest.main()
