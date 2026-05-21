package io.shakecheck.android.ble

interface ShakeCheckBleScanner {
    /**
     * Returns local-only observations.
     *
     * The caller must summarize these observations before invoking the
     * ShakeCheck SDK proof layer.
     */
    suspend fun scanWindow(windowMillis: Long): List<BleObservation>
}

class NoopBleScanner : ShakeCheckBleScanner {
    override suspend fun scanWindow(windowMillis: Long): List<BleObservation> = emptyList()
}

fun summarizeBleObservations(
    observations: List<BleObservation>,
    scanWindowMillis: Long,
    permissionLimited: Boolean = false,
): BleScanSummary {
    if (observations.isEmpty()) {
        return BleScanSummary(
            observationCount = 0,
            distinctVendorBuckets = 0,
            entropy01 = 0.0,
            rssiSpread = 0,
            scanWindowMillis = scanWindowMillis,
            permissionLimited = permissionLimited,
        )
    }
    val distinctVendors = observations.map { it.vendorBucket }.toSet().size
    val rssiSpread = observations.maxOf { it.rssi } - observations.minOf { it.rssi }
    val entropy = ((distinctVendors / 10.0) * 0.6 + (rssiSpread.coerceAtMost(60) / 60.0) * 0.4)
        .coerceIn(0.0, 1.0)
    return BleScanSummary(
        observationCount = observations.size,
        distinctVendorBuckets = distinctVendors,
        entropy01 = entropy,
        rssiSpread = rssiSpread,
        scanWindowMillis = scanWindowMillis,
        permissionLimited = permissionLimited,
    )
}
