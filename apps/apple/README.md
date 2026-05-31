# ShakeCheck Apple Handheld App

Apple handheld app target for iPhone and iPad.

Initial role:

- Foreground blind treasure hunt.
- Nearby witness participation through CoreBluetooth/NearbyInteraction adapters.
- Wallet display for pending e-Checks and local proof receipts.
- Secure key storage through Keychain/Secure Enclave adapters.
- Privacy-safe sensor calibration export.

Important constraints:

- Do not assume always-on background scanning.
- Do not upload raw GPS traces, raw Bluetooth identifiers, contact graphs, or stable device IDs.
- Treat exact location hints as unsafe. Blind treasure hints must stay coarse.
- High-value payments require PC Vault or later settlement confirmation.

Current scaffold:

- `ShakeCheckAppleApp.swift`: SwiftUI entry point.
- `HuntDashboardView.swift`: foreground hunt dashboard.
- `AppNodeManifest.swift`: Apple handheld network role contract.
- `BlindTreasureMatcher.swift`: local commitment match and reward decay.
- `ShakeBeaconFrame.swift`: privacy-safe rotating pseudonym beacon frame.
- `ForegroundEncounterScanner.swift`: foreground CoreBluetooth scanner for nearby ShakeCheck peers.
- `ForegroundEncounterAdvertiser.swift`: foreground CoreBluetooth advertiser for local peer discovery.
- `ActiveEncounterChallenge.swift`: nonce/HMAC active challenge contract for relay-resistant encounters.
- `SensorCalibrationLog.swift`: privacy-safe CSV schema compatible with simulator calibration.
- `StationaryRelayContract.swift`: stationary pairing payload, endpoint, ingest payload schema.
- `StationaryRelayClient.swift`: authenticated URLSession POST relay with 202/401/429/network handling.
- `StationaryRelayOutbox.swift`: bounded local retry queue for rate limit and network failures.

Relay client notes:

- `202` accepted and duplicate responses are success paths.
- `401` requires re-pairing.
- `429` requires backoff, not immediate retry loops.
- Network failures and `429` should be stored in the local outbox with bounded retries.
- Exact location traces and raw Bluetooth identifiers must not be encoded in payloads.
