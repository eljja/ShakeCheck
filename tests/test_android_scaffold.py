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
        self.assertIn("validatePublicSafe", source)
        self.assertNotIn("wifiBssid", source)
        self.assertNotIn("bleMac", source)

    def test_manifest_declares_ble_permissions(self) -> None:
        manifest = (ROOT / "apps/android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn("android.permission.BLUETOOTH_SCAN", manifest)
        self.assertIn("android.permission.BLUETOOTH_CONNECT", manifest)


if __name__ == "__main__":
    unittest.main()
