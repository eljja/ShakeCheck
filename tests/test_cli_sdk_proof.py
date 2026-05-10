from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

from shakecheck_sim.cli import main


class CLISDKProofTests(unittest.TestCase):
    def test_sdk_proof_outputs_decision(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = main(["sdk-proof", "--amount", "12", "--risk", "0.1"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["decision"], "instant_ok")
        self.assertEqual(payload["finality"], "local_instant")

    def test_sdk_proof_low_k_anonymity_is_not_instant(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = main(["sdk-proof", "--amount", "12", "--risk", "0.1", "--k-anonymity", "3"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertNotEqual(payload["decision"], "instant_ok")


if __name__ == "__main__":
    unittest.main()
