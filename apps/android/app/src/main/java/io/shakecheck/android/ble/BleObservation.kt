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
    /**
     * Salted and time-bucketed local hash. This is not a stable identifier and
     * must not be uploaded into a proof envelope.
     */
    val ephemeralAddressHash: String,
    val shakePseudonymPrefix: String? = null,
)

data class BleScanSummary(
    val observationCount: Int,
    val distinctVendorBuckets: Int,
    val entropy01: Double,
    val rssiSpread: Int,
    val scanWindowMillis: Long,
    val permissionLimited: Boolean,
)
