from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from shakecheck_stationary import StationaryServerConfig, StationaryServerState, build_stationary_manifest


ROOT = Path(__file__).resolve().parents[1]


class HandheldAndStationaryScaffoldTests(unittest.TestCase):
    def test_android_handheld_game_server_files_exist(self) -> None:
        required = [
            "apps/android/app/src/main/java/io/shakecheck/android/network/ShakeCheckNodeRole.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/network/HandheldServerState.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayContract.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayClient.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayOutbox.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeCheckBleAdvertiser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBleAdvertiser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeBeaconParser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ActiveEncounterChallenge.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/treasure/BlindTreasureMatcher.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/logs/SensorLogExporter.kt",
        ]
        for relative in required:
            self.assertTrue((ROOT / relative).exists(), relative)

    def test_apple_handheld_files_exist(self) -> None:
        required = [
            "apps/apple/README.md",
            "apps/apple/ShakeCheckApple/App/ShakeCheckAppleApp.swift",
            "apps/apple/ShakeCheckApple/Models/AppNodeManifest.swift",
            "apps/apple/ShakeCheckApple/Models/HuntState.swift",
            "apps/apple/ShakeCheckApple/Services/BlindTreasureMatcher.swift",
            "apps/apple/ShakeCheckApple/Services/ShakeBeaconFrame.swift",
            "apps/apple/ShakeCheckApple/Services/ForegroundEncounterScanner.swift",
            "apps/apple/ShakeCheckApple/Services/ForegroundEncounterAdvertiser.swift",
            "apps/apple/ShakeCheckApple/Services/ActiveEncounterChallenge.swift",
            "apps/apple/ShakeCheckApple/Services/SensorCalibrationLog.swift",
            "apps/apple/ShakeCheckApple/Services/StationaryRelayContract.swift",
            "apps/apple/ShakeCheckApple/Services/StationaryRelayClient.swift",
            "apps/apple/ShakeCheckApple/Services/StationaryRelayOutbox.swift",
            "apps/apple/ShakeCheckApple/Views/HuntDashboardView.swift",
        ]
        for relative in required:
            self.assertTrue((ROOT / relative).exists(), relative)

    def test_stationary_platform_readmes_exist(self) -> None:
        for relative in ("apps/windows/README.md", "apps/linux/README.md", "apps/macos/README.md"):
            self.assertTrue((ROOT / relative).exists(), relative)

    def test_stationary_manifest_uses_platform_role(self) -> None:
        config = StationaryServerConfig(platform="windows", node_id="win-dev")
        manifest = build_stationary_manifest(config)

        self.assertEqual(manifest.role.value, "windows_stationary")
        self.assertIn("stationary_witness", [mode.value for mode in manifest.modes])

    def test_stationary_cli_status_outputs_public_manifest(self) -> None:
        output = subprocess.check_output(
            [
                sys.executable,
                "-m",
                "shakecheck_stationary.cli",
                "status",
                "--platform",
                "linux",
                "--node-id",
                "linux-dev",
            ],
            cwd=ROOT,
            text=True,
        )
        payload = json.loads(output)

        self.assertEqual(payload["manifest"]["role"], "linux_stationary")
        self.assertEqual(payload["manifest"]["privacy_policy"], "no_raw_device_location_social")
        self.assertFalse(payload["auth_required"])

    def test_stationary_state_public_status_has_no_raw_markers(self) -> None:
        state = StationaryServerState(StationaryServerConfig(platform="macos", node_id="mac-dev"))
        encoded = json.dumps(state.public_status())

        self.assertNotIn("raw_gps", encoded)
        self.assertNotIn("raw_ble", encoded)

    def test_android_relay_contract_declares_pairing_header(self) -> None:
        source = (
            ROOT / "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayContract.kt"
        ).read_text(encoding="utf-8")

        self.assertIn("X-ShakeCheck-Token", source)
        self.assertIn("requestHeaders", source)
        self.assertIn("toWireMap", source)
        self.assertIn("event_id", source)
        self.assertIn("relay_resistance", source)
        self.assertIn("CHALLENGE", source)
        self.assertIn("ChallengeIngestPayload", source)
        self.assertIn("round_trip_ms", source)
        self.assertIn("maxRetries", source)
        self.assertIn("initialBackoffMillis", source)
        self.assertIn("StationaryPairingPayload", source)
        self.assertIn("expiresAtUnix", source)

    def test_android_relay_client_handles_http_statuses(self) -> None:
        source = (
            ROOT / "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayClient.kt"
        ).read_text(encoding="utf-8")

        self.assertIn("HttpURLConnection", source)
        self.assertIn("StationaryRelayStatus", source)
        self.assertIn("RATE_LIMITED", source)
        self.assertIn("UNAUTHORIZED", source)
        self.assertIn("NETWORK_ERROR", source)
        self.assertIn("shouldRetry", source)

    def test_android_relay_outbox_bounds_retry_queue(self) -> None:
        source = (
            ROOT / "apps/android/app/src/main/java/io/shakecheck/android/network/StationaryRelayOutbox.kt"
        ).read_text(encoding="utf-8")

        self.assertIn("maxQueueSize", source)
        self.assertIn("maxAttempts", source)
        self.assertIn("RATE_LIMITED", source)
        self.assertIn("NETWORK_ERROR", source)
        self.assertIn("removeFirst", source)

    def test_apple_relay_contract_declares_pairing_header(self) -> None:
        source = (ROOT / "apps/apple/ShakeCheckApple/Services/StationaryRelayContract.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("X-ShakeCheck-Token", source)
        self.assertIn("requestHeaders", source)
        self.assertIn("CodingKeys", source)
        self.assertIn("event_id", source)
        self.assertIn("relay_resistance", source)
        self.assertIn("challenge", source)
        self.assertIn("ChallengeIngestPayload", source)
        self.assertIn("round_trip_ms", source)
        self.assertIn("maxRetries", source)
        self.assertIn("initialBackoffMillis", source)
        self.assertIn("StationaryPairingPayload", source)
        self.assertIn("expires_at_unix", source)

    def test_apple_relay_client_handles_http_statuses(self) -> None:
        source = (ROOT / "apps/apple/ShakeCheckApple/Services/StationaryRelayClient.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("URLSession", source)
        self.assertIn("StationaryRelayStatus", source)
        self.assertIn("rateLimited", source)
        self.assertIn("unauthorized", source)
        self.assertIn("networkError", source)
        self.assertIn("shouldRetry", source)

    def test_apple_relay_outbox_bounds_retry_queue(self) -> None:
        source = (ROOT / "apps/apple/ShakeCheckApple/Services/StationaryRelayOutbox.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("maxQueueSize", source)
        self.assertIn("maxAttempts", source)
        self.assertIn("rateLimited", source)
        self.assertIn("networkError", source)
        self.assertIn("removeFirst", source)

    def test_apple_foreground_scanner_uses_public_rotating_pseudonym(self) -> None:
        scanner = (ROOT / "apps/apple/ShakeCheckApple/Services/ForegroundEncounterScanner.swift").read_text(
            encoding="utf-8"
        )
        frame = (ROOT / "apps/apple/ShakeCheckApple/Services/ShakeBeaconFrame.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("CoreBluetooth", scanner)
        self.assertIn("startForegroundScan", scanner)
        self.assertIn("rotatingPseudonym", scanner)
        self.assertIn("compactServiceData", frame)
        self.assertIn("validatePublicSafe", frame)
        self.assertNotIn("identifier.uuidString", scanner)
        self.assertNotIn("CBPeripheral.identifier", scanner)

    def test_apple_foreground_advertiser_uses_public_service_data(self) -> None:
        source = (ROOT / "apps/apple/ShakeCheckApple/Services/ForegroundEncounterAdvertiser.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("CBPeripheralManager", source)
        self.assertIn("startForegroundAdvertise", source)
        self.assertIn("compactServiceData", source)
        self.assertIn("CBAdvertisementDataServiceDataKey", source)
        self.assertNotIn("CBAdvertisementDataLocalNameKey", source)
        self.assertNotIn("identifier.uuidString", source)

    def test_apple_active_challenge_contract_uses_nonce_hmac_and_rtt_gate(self) -> None:
        source = (ROOT / "apps/apple/ShakeCheckApple/Services/ActiveEncounterChallenge.swift").read_text(
            encoding="utf-8"
        )

        self.assertIn("CryptoKit", source)
        self.assertIn("ActiveEncounterChallenge", source)
        self.assertIn("ActiveEncounterChallengeResponse", source)
        self.assertIn("HMAC<SHA256>", source)
        self.assertIn("maxRoundTripMillis", source)
        self.assertIn("round_trip_too_slow", source)
        self.assertIn("mac_mismatch", source)
        self.assertIn("validatePublicSafe", source)
        self.assertNotIn("identifier.uuidString", source)
        self.assertNotIn("rawGps", source)


if __name__ == "__main__":
    unittest.main()
