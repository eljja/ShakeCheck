# ShakeCheck Android App

Android is the first mobile feasibility target.

Initial milestones:

1. BLE scan spike.
2. Convert platform observations into `LocalContextSummary`.
3. Estimate `PhysicalAssuranceDto` for relay, cluster, and platform risk.
4. Create local ticket/auth/witness receipts through the SDK.
5. Show instant/pending/fallback/rejected state clearly.
6. Add payment or mining flows only after proof collection is stable.

No raw GPS trace, raw Wi-Fi/BLE identifiers, or stable global device id should be uploaded.

Current scaffold:

- `ble/BleObservation.kt`: local-only BLE observation model.
- `ble/ShakeCheckBleScanner.kt`: scan window contract and BLE summary helper.
- `ble/AndroidBleScanner.kt`: Android BLE scan window implementation.
- `ble/AndroidBlePermissionChecker.kt`: Android BLE permission checker.
- `ble/ShakeCheckBleAdvertiser.kt`: privacy-safe rotating pseudonym beacon contract.
- `ble/AndroidBleAdvertiser.kt`: Android BLE advertise implementation for handheld discovery.
- `ble/ShakeBeaconParser.kt`: compact ShakeCheck service-data parser for discovered peers.
- `ble/ActiveEncounterChallenge.kt`: nonce/HMAC active challenge contract for relay-resistant encounters.
- `sdk/AndroidContextAdapter.kt`: raw Android context to privacy-safe summary.
- `sdk/LocalContextSummaryDto.kt`: Android DTO matching the SDK context and physical assurance contract.
- `network/StationaryRelayContract.kt`: stationary server URL, pairing token, ingest payload schema.
- `network/StationaryRelayClient.kt`: authenticated POST relay client with 202/401/429/network handling.
- `network/StationaryRelayOutbox.kt`: bounded local retry queue for rate limit and network failures.
- `treasure/BlindTreasureMatcher.kt`: local blind treasure commitment matcher.
- `logs/SensorLogExporter.kt`: privacy-safe sensor calibration CSV exporter.

Near-term product target:

Build an offline ticket activation demo before generic payment/mainnet work. BLE should improve confidence, but QR/NFC fallback and active challenge must remain first-class paths.

Relay client notes:

- `202` accepted and duplicate responses are success paths.
- `401` requires re-pairing.
- `429` requires backoff, not immediate retry loops.
- Network failures and `429` should be stored in the local outbox with bounded retries.
- Raw GPS, raw BLE/Wi-Fi identifiers, and social graph data must never be sent.
