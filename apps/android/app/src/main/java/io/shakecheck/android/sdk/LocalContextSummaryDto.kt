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
    val physicalAssurance: PhysicalAssuranceDto = PhysicalAssuranceDto.unverifiedForeground(),
)

data class PhysicalAssuranceDto(
    val relayResistance: Double,
    val clusterConfidence: Double,
    val platformReliability: Double,
    val hardwareBackedKey: Boolean,
    val activeChallenge: Boolean,
    val observationMode: String,
) {
    companion object {
        fun unverifiedForeground() = PhysicalAssuranceDto(
            relayResistance = 0.0,
            clusterConfidence = 0.0,
            platformReliability = 0.0,
            hardwareBackedKey = false,
            activeChallenge = false,
            observationMode = "foreground_active",
        )
    }
}

fun LocalContextSummaryDto.validatePublicSafe() {
    require(coarseCell.isNotBlank()) { "coarseCell is required" }
    require(timeBucket.isNotBlank()) { "timeBucket is required" }
    require(rfEntropyBucket in 0..5) { "rfEntropyBucket must be between 0 and 5" }
    require(locationConsistency in 0.0..1.0) { "locationConsistency must be between 0 and 1" }
    require(kAnonymity >= 0) { "kAnonymity must be non-negative" }
    require(physicalAssurance.relayResistance in 0.0..1.0) { "relayResistance must be between 0 and 1" }
    require(physicalAssurance.clusterConfidence in 0.0..1.0) { "clusterConfidence must be between 0 and 1" }
    require(physicalAssurance.platformReliability in 0.0..1.0) { "platformReliability must be between 0 and 1" }
    require(physicalAssurance.observationMode in setOf(
        "foreground_active",
        "background_passive",
        "qr_nfc_fallback",
        "stationary_node",
        "hardware_lab",
    )) { "unsupported observationMode" }

    val serialized = listOf(coarseCell, timeBucket).joinToString("|").lowercase()
    val forbidden = listOf("raw_", "bssid", "ssid", "ble_mac", "gps_trace", "imei", "serial", "accelerometer_trace")
    require(forbidden.none { serialized.contains(it) }) {
        "LocalContextSummaryDto contains forbidden raw marker"
    }
}
