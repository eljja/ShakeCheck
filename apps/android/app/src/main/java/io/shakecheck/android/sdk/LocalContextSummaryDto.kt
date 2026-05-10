package io.shakecheck.android.sdk

/**
 * Android-side DTO matching the Python SDK LocalContextSummary contract.
 *
 * This DTO is intentionally coarse. Raw GPS, raw BLE identifiers, Wi-Fi BSSID,
 * SSID, and behavior traces are prohibited.
 */
data class LocalContextSummaryDto(
    val coarseCell: String,
    val timeBucket: String,
    val rfEntropyBucket: Int,
    val locationConsistency: Double,
    val kAnonymity: Int,
)

fun LocalContextSummaryDto.validatePublicSafe() {
    require(coarseCell.isNotBlank()) { "coarseCell is required" }
    require(timeBucket.isNotBlank()) { "timeBucket is required" }
    require(rfEntropyBucket in 0..5) { "rfEntropyBucket must be between 0 and 5" }
    require(locationConsistency in 0.0..1.0) { "locationConsistency must be between 0 and 1" }
    require(kAnonymity >= 0) { "kAnonymity must be non-negative" }

    val serialized = listOf(coarseCell, timeBucket).joinToString("|").lowercase()
    val forbidden = listOf("raw_", "bssid", "ssid", "ble_mac", "gps_trace", "imei", "serial")
    require(forbidden.none { serialized.contains(it) }) {
        "LocalContextSummaryDto contains forbidden raw marker"
    }
}

