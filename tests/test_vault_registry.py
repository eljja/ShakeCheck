from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from shakecheck_sdk import DeviceBinding
from shakecheck_vault.cli import main as vault_main
from shakecheck_vault.registry import VaultRegistry


class VaultRegistryTests(unittest.TestCase):
    def test_add_activate_and_revoke_device(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            registry = VaultRegistry(Path(tmp) / "registry.json")
            pending = registry.add_pending(
                device_id="device-1",
                binding=DeviceBinding("phone", "cluster-a", 0.4),
                paired_at_seconds=100,
                active_after_seconds=200,
            )
            self.assertEqual(pending.status, "pending")
            self.assertEqual(registry.activate_due(now_seconds=199), [])
            activated = registry.activate_due(now_seconds=200)
            self.assertEqual(activated[0].status, "active")
            revoked = registry.revoke(device_id="device-1", now_seconds=300)
            self.assertEqual(revoked.status, "revoked")
            self.assertTrue(revoked.binding.revoked)

    def test_duplicate_pending_device_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            registry = VaultRegistry(Path(tmp) / "registry.json")
            kwargs = dict(
                device_id="device-1",
                binding=DeviceBinding("phone", "cluster-a", 0.4),
                paired_at_seconds=100,
                active_after_seconds=200,
            )
            registry.add_pending(**kwargs)
            with self.assertRaises(ValueError):
                registry.add_pending(**kwargs)

    def test_registry_cli_adds_device(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "registry.json")
            stream = io.StringIO()
            with redirect_stdout(stream):
                code = vault_main(["registry", "--path", path])
            self.assertEqual(code, 0)
            payload = json.loads(stream.getvalue())
            self.assertEqual(payload["added"]["status"], "pending")

    def test_registry_cli_add_is_idempotent_for_demo_device(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "registry.json")
            first_stream = io.StringIO()
            with redirect_stdout(first_stream):
                self.assertEqual(vault_main(["registry", "--path", path]), 0)
            stream = io.StringIO()
            with redirect_stdout(stream):
                code = vault_main(["registry", "--path", path])
            self.assertEqual(code, 0)
            payload = json.loads(stream.getvalue())
            self.assertEqual(len(payload["devices"]), 1)


if __name__ == "__main__":
    unittest.main()
