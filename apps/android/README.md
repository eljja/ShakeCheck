# ShakeCheck Android App

Android is the first mobile feasibility target.

Initial milestones:

1. BLE scan spike.
2. Convert platform observations into `LocalContextSummary`.
3. Create local payment/auth/witness receipts through the SDK.
4. Show instant/pending/rejected state clearly.
5. Add mining quest UI after proof collection is stable.

No raw GPS trace, raw Wi-Fi/BLE identifiers, or stable global device id should be uploaded.

Current scaffold:

- `ble/BleObservation.kt`: local-only BLE observation model.
- `ble/ShakeCheckBleScanner.kt`: scan window contract and BLE summary helper.
- `ble/AndroidBleScanner.kt`: Android BLE scan window implementation.
- `ble/AndroidBlePermissionChecker.kt`: Android BLE permission checker.
- `sdk/AndroidContextAdapter.kt`: raw Android context to privacy-safe summary.
- `sdk/LocalContextSummaryDto.kt`: Android DTO matching the SDK context contract.
