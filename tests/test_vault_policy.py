from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

from shakecheck_vault.cli import main as vault_main
from shakecheck_vault.policy import VaultAction, VaultPolicy, VaultRequest, VaultStatus, evaluate_vault_request


class VaultPolicyTests(unittest.TestCase):
    def test_small_confirmed_payment_is_approved(self) -> None:
        decision = evaluate_vault_request(
            request=VaultRequest(VaultAction.COSIGN_PAYMENT, 25.0, 100, user_confirmed=True),
            policy=VaultPolicy(),
        )
        self.assertEqual(decision.status, VaultStatus.APPROVED)

    def test_unconfirmed_guarded_payment_requires_confirmation(self) -> None:
        decision = evaluate_vault_request(
            request=VaultRequest(VaultAction.COSIGN_PAYMENT, 250.0, 100, user_confirmed=False),
            policy=VaultPolicy(),
        )
        self.assertEqual(decision.status, VaultStatus.REQUIRES_USER_CONFIRMATION)

    def test_large_payment_requires_delay(self) -> None:
        decision = evaluate_vault_request(
            request=VaultRequest(VaultAction.COSIGN_PAYMENT, 2_000.0, 100, user_confirmed=True),
            policy=VaultPolicy(),
        )
        self.assertEqual(decision.status, VaultStatus.REQUIRES_DELAY)
        self.assertEqual(decision.effective_after_seconds, 86_500)

    def test_frozen_vault_blocks_cosign(self) -> None:
        decision = evaluate_vault_request(
            request=VaultRequest(VaultAction.COSIGN_PAYMENT, 25.0, 100, user_confirmed=True),
            policy=VaultPolicy(frozen=True),
        )
        self.assertEqual(decision.status, VaultStatus.FROZEN)

    def test_vault_cli_outputs_status(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = vault_main(["cosign", "--amount", "250"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["vault_status"], "requires_user_confirmation")


if __name__ == "__main__":
    unittest.main()
