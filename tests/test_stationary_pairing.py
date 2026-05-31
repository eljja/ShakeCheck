from __future__ import annotations

import json
import subprocess
import sys
import unittest

from shakecheck_stationary import create_pairing_payload, parse_pairing_deeplink


class StationaryPairingTests(unittest.TestCase):
    def test_pairing_payload_deeplink_round_trip(self) -> None:
        payload = create_pairing_payload(
            node_id="linux-dev",
            base_url="http://127.0.0.1:8765",
            ttl_seconds=600,
            now=1_000,
        )

        parsed = parse_pairing_deeplink(payload.to_deeplink(now=1_001), now=1_001)

        self.assertEqual(parsed.node_id, "linux-dev")
        self.assertEqual(parsed.base_url, "http://127.0.0.1:8765")
        self.assertEqual(parsed.ingest_token, payload.ingest_token)

    def test_pairing_payload_rejects_expired_deeplink(self) -> None:
        payload = create_pairing_payload(
            node_id="linux-dev",
            base_url="http://127.0.0.1:8765",
            ttl_seconds=600,
            now=1_000,
        )

        with self.assertRaises(ValueError):
            parse_pairing_deeplink(payload.to_deeplink(now=1_001), now=1_700)

    def test_pairing_code_cli_outputs_serve_command_hint(self) -> None:
        output = subprocess.check_output(
            [
                sys.executable,
                "-m",
                "shakecheck_stationary.cli",
                "pairing-code",
                "--platform",
                "linux",
                "--node-id",
                "linux-dev",
                "--ttl-seconds",
                "600",
            ],
            text=True,
        )
        payload = json.loads(output)

        self.assertIn("deeplink", payload)
        self.assertIn("--ingest-token", payload["serve_command_hint"])
        self.assertEqual(payload["pairing"]["node_id"], "linux-dev")


if __name__ == "__main__":
    unittest.main()
