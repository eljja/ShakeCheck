from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

from shakecheck_sdk import DeviceBinding
from shakecheck_vault.cli import main as vault_main
from shakecheck_vault.pairing import VaultPairingSession, evaluate_pairing_response
from shakecheck_vault.policy import VaultPolicy, VaultStatus


class VaultPairingTests(unittest.TestCase):
    def test_pairing_requires_user_confirmation(self) -> None:
        session = VaultPairingSession(vault_secret=b"v" * 32)
        challenge = session.create_challenge(now_seconds=100)
        response = session.sign_device_response(
            challenge=challenge,
            binding=DeviceBinding("phone", "cluster-a", 0.3),
            device_secret=b"d" * 32,
            user_confirmed=False,
        )
        result = evaluate_pairing_response(
            challenge=challenge,
            response=response,
            device_secret=b"d" * 32,
            now_seconds=120,
            policy=VaultPolicy(),
        )
        self.assertEqual(result.decision.status, VaultStatus.REQUIRES_USER_CONFIRMATION)
        self.assertIsNone(result.device_binding)

    def test_confirmed_pairing_requires_delay(self) -> None:
        session = VaultPairingSession(vault_secret=b"v" * 32)
        challenge = session.create_challenge(now_seconds=100)
        response = session.sign_device_response(
            challenge=challenge,
            binding=DeviceBinding("phone", "cluster-a", 0.3),
            device_secret=b"d" * 32,
            user_confirmed=True,
        )
        result = evaluate_pairing_response(
            challenge=challenge,
            response=response,
            device_secret=b"d" * 32,
            now_seconds=120,
            policy=VaultPolicy(recovery_delay_seconds=600),
        )
        self.assertEqual(result.decision.status, VaultStatus.REQUIRES_DELAY)
        self.assertEqual(result.decision.effective_after_seconds, 720)
        self.assertEqual(result.device_binding.device_label, "phone")

    def test_expired_pairing_is_rejected(self) -> None:
        session = VaultPairingSession(vault_secret=b"v" * 32, challenge_ttl_seconds=5)
        challenge = session.create_challenge(now_seconds=100)
        response = session.sign_device_response(
            challenge=challenge,
            binding=DeviceBinding("phone", "cluster-a", 0.3),
            device_secret=b"d" * 32,
            user_confirmed=True,
        )
        result = evaluate_pairing_response(
            challenge=challenge,
            response=response,
            device_secret=b"d" * 32,
            now_seconds=106,
            policy=VaultPolicy(),
        )
        self.assertEqual(result.decision.status, VaultStatus.REJECTED)

    def test_pair_cli_outputs_status(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = vault_main(["pair", "--confirmed"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["pairing_status"], "requires_delay")


if __name__ == "__main__":
    unittest.main()

