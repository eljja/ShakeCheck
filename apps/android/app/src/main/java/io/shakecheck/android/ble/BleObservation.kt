package io.shakecheck.android.ble

/**
 * Local-only BLE observation.
 *
 * Do not serialize this object into proofs, logs, analytics, settlement, or
 * network requests. Convert it to LocalContextSummaryDto first.
 */
data class BleObservation(
    val observedAtMillis: Long,
    val rssi: Int,
    val vendorBucket: Int,
    val ephemeralAddressHash: String,
)

data class BleScanSummary(
    val observationCount: Int,
    val distinctVendorBuckets: Int,
    val entropy01: Double,
)

