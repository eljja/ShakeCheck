from __future__ import annotations

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class AndroidScaffoldTests(unittest.TestCase):
    def test_android_scaffold_files_exist(self) -> None:
        required = [
            "apps/android/settings.gradle.kts",
            "apps/android/app/build.gradle.kts",
            "apps/android/app/src/main/AndroidManifest.xml",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeCheckBleScanner.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBleScanner.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeCheckBleAdvertiser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBleAdvertiser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeBeaconParser.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/ActiveEncounterChallenge.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBlePermissionChecker.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/sdk/AndroidContextAdapter.kt",
            "apps/android/app/src/main/java/io/shakecheck/android/sdk/LocalContextSummaryDto.kt",
        ]
        for relative in required:
            self.assertTrue((ROOT / relative).exists(), relative)

    def test_android_context_adapter_uses_summary_contract(self) -> None:
        source = (ROOT / "apps/android/app/src/main/java/io/shakecheck/android/sdk/AndroidContextAdapter.kt").read_text(
            encoding="utf-8"
        )
        self.assertIn("LocalContextSummaryDto", source)
        self.assertIn("PhysicalAssuranceDto", source)
        self.assertIn("estimateRelayResistance", source)
        self.assertIn("validatePublicSafe", source)
        self.assertNotIn("wifiBssid", source)
        self.assertNotIn("bleMac", source)

    def test_manifest_declares_ble_permissions(self) -> None:
        manifest = (ROOT / "apps/android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn("android.permission.BLUETOOTH_SCAN", manifest)
        self.assertIn("android.permission.BLUETOOTH_CONNECT", manifest)
        self.assertIn("android.permission.BLUETOOTH_ADVERTISE", manifest)

    def test_android_ble_scanner_hashes_address_with_salt(self) -> None:
        source = (ROOT / "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBleScanner.kt").read_text(
            encoding="utf-8"
        )
        self.assertIn("scanSalt", source)
        self.assertIn("SHA-256", source)
        self.assertIn("hashEphemeralAddress", source)
        self.assertIn("ShakeBeaconParser.parseCompactServiceData", source)
        self.assertIn("shakePseudonymPrefix", source)
        self.assertNotIn("address = device", source)

    def test_android_build_declares_coroutines(self) -> None:
        build = (ROOT / "apps/android/app/build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("kotlinx-coroutines-android", build)

    def test_android_ble_advertiser_uses_rotating_pseudonym_payload(self) -> None:
        source = (ROOT / "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeCheckBleAdvertiser.kt").read_text(
            encoding="utf-8"
        )
        android_source = (
            ROOT / "apps/android/app/src/main/java/io/shakecheck/android/ble/AndroidBleAdvertiser.kt"
        ).read_text(encoding="utf-8")

        self.assertIn("rotatingPseudonym", source)
        self.assertIn("toCompactServiceData", source)
        self.assertIn("BLUETOOTH_ADVERTISE", android_source)
        self.assertIn("setIncludeDeviceName(false)", android_source)
        self.assertNotIn("device.address", source)
        self.assertNotIn("deviceName", source)

    def test_android_beacon_parser_decodes_compact_frame(self) -> None:
        source = (ROOT / "apps/android/app/src/main/java/io/shakecheck/android/ble/ShakeBeaconParser.kt").read_text(
            encoding="utf-8"
        )

        self.assertIn("ParsedShakeBeacon", source)
        self.assertIn("MIN_COMPACT_FRAME_BYTES = 16", source)
        self.assertIn("rotatingPseudonymPrefix", source)
        self.assertIn("epochHashHex", source)
        self.assertIn("decodeCapabilities", source)

    def test_android_active_challenge_contract_uses_nonce_hmac_and_rtt_gate(self) -> None:
        source = (
            ROOT / "apps/android/app/src/main/java/io/shakecheck/android/ble/ActiveEncounterChallenge.kt"
        ).read_text(encoding="utf-8")

        self.assertIn("ActiveEncounterChallenge", source)
        self.assertIn("ActiveEncounterChallengeResponse", source)
        self.assertIn("HmacSHA256", source)
        self.assertIn("maxRoundTripMillis", source)
        self.assertIn("round_trip_too_slow", source)
        self.assertIn("mac_mismatch", source)
        self.assertIn("validatePublicSafe", source)
        self.assertNotIn("device.address", source)
        self.assertNotIn("rawGps", source)


if __name__ == "__main__":
    unittest.main()
