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
- `sdk/AndroidContextAdapter.kt`: raw Android context to privacy-safe summary.
- `sdk/LocalContextSummaryDto.kt`: Android DTO matching the SDK context and physical assurance contract.

Near-term product target:

Build an offline ticket activation demo before generic payment/mainnet work. BLE should improve confidence, but QR/NFC fallback and active challenge must remain first-class paths.
