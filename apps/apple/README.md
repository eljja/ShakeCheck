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
- `SensorCalibrationLog.swift`: privacy-safe CSV schema compatible with simulator calibration.
