from __future__ import annotations

import unittest

from shakecheck_sdk import AppRole, NodeMode, TreasureEpochContract, default_manifest


class AppProtocolTests(unittest.TestCase):
    def test_default_handheld_manifest_contains_hunt_witness_wallet_and_relay(self) -> None:
        manifest = default_manifest(AppRole.ANDROID_HANDHELD, node_id="android-dev")
        payload = manifest.public_payload()

        self.assertEqual(payload["role"], "android_handheld")
        self.assertIn(NodeMode.HUNT.value, payload["modes"])
        self.assertIn(NodeMode.WITNESS.value, payload["modes"])
        self.assertIn(NodeMode.WALLET.value, payload["modes"])
        self.assertIn(NodeMode.LOCAL_RELAY.value, payload["modes"])

    def test_default_stationary_manifest_contains_server_modes(self) -> None:
        manifest = default_manifest(AppRole.LINUX_STATIONARY, node_id="linux-dev")
        payload = manifest.public_payload()

        self.assertIn(NodeMode.PC_VAULT.value, payload["modes"])
        self.assertIn(NodeMode.STATIONARY_WITNESS.value, payload["modes"])
        self.assertIn(NodeMode.SETTLEMENT_RELAY.value, payload["modes"])
        self.assertIn(NodeMode.CALIBRATION_COLLECTOR.value, payload["modes"])

    def test_manifest_rejects_public_raw_markers(self) -> None:
        manifest = default_manifest(AppRole.APPLE_HANDHELD, node_id="ble_mac_leak")

        with self.assertRaises(ValueError):
            manifest.public_payload()

    def test_treasure_epoch_contract_validates_time_and_commitment(self) -> None:
        epoch = TreasureEpochContract(
            epoch_id="epoch-1",
            epoch_salt="salt",
            commitment="a" * 64,
            reward_budget=100.0,
            starts_at_unix_ms=1,
            ends_at_unix_ms=2,
        )

        epoch.validate()


if __name__ == "__main__":
    unittest.main()
