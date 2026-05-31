from __future__ import annotations

import json
import unittest

from shakecheck_sdk import (
    RotatingPseudonymConfig,
    ShakeBeaconFrame,
    assert_beacon_public_safe,
    build_beacon_frame,
    derive_rotating_pseudonym,
)


class BeaconContractTests(unittest.TestCase):
    def test_rotating_pseudonym_is_stable_inside_bucket_and_rotates(self) -> None:
        base = RotatingPseudonymConfig(
            device_secret=b"this-is-a-local-secret-only",
            epoch_id="epoch-2026-06-01",
            time_bucket="bucket-1",
        )
        same = RotatingPseudonymConfig(
            device_secret=b"this-is-a-local-secret-only",
            epoch_id="epoch-2026-06-01",
            time_bucket="bucket-1",
        )
        rotated = RotatingPseudonymConfig(
            device_secret=b"this-is-a-local-secret-only",
            epoch_id="epoch-2026-06-01",
            time_bucket="bucket-2",
        )

        self.assertEqual(derive_rotating_pseudonym(base), derive_rotating_pseudonym(same))
        self.assertNotEqual(derive_rotating_pseudonym(base), derive_rotating_pseudonym(rotated))

    def test_beacon_payload_exposes_only_public_fields(self) -> None:
        frame = build_beacon_frame(
            config=RotatingPseudonymConfig(
                device_secret=b"another-local-secret",
                epoch_id="blind-treasure-1",
                time_bucket="15m-42",
            ),
            not_before_ms=1_800_000,
            not_after_ms=2_700_000,
        )
        payload = frame.public_payload()
        encoded = json.dumps(payload, sort_keys=True)

        self.assertIn("rotating_pseudonym", payload)
        self.assertNotIn("raw_gps", encoded)
        self.assertNotIn("raw_ble", encoded)
        self.assertNotIn("mac_address", encoded)
        self.assertNotIn("social_graph", encoded)
        assert_beacon_public_safe(frame)

    def test_public_marker_rejection_blocks_raw_identifiers(self) -> None:
        frame = ShakeBeaconFrame(
            protocol_version="shakecheck-beacon-v0",
            epoch_id="epoch-1",
            rotating_pseudonym="ble_mac_address_should_fail",
            capabilities=("hunt",),
            not_before_ms=1,
            not_after_ms=2,
        )

        with self.assertRaises(ValueError):
            frame.public_payload()

    def test_rotating_pseudonym_must_be_hex(self) -> None:
        frame = ShakeBeaconFrame(
            protocol_version="shakecheck-beacon-v0",
            epoch_id="epoch-1",
            rotating_pseudonym="not-a-valid-hex-value",
            capabilities=("hunt",),
            not_before_ms=1,
            not_after_ms=2,
        )

        with self.assertRaises(ValueError):
            frame.public_payload()


if __name__ == "__main__":
    unittest.main()
