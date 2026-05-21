package io.shakecheck.android.sdk

import io.shakecheck.android.ble.BleScanSummary
import kotlin.math.ceil
import kotlin.math.floor

data class AndroidRawContext(
    val latitude: Double,
    val longitude: Double,
    val timestampSeconds: Long,
    val ble: BleScanSummary,
    val locationConsistency: Double,
    val nearbyPopulationHint: Int,
    val hardwareBackedKey: Boolean = false,
    val activeChallenge: Boolean = false,
    val observationMode: String = "foreground_active",
)

class AndroidContextAdapter {
    fun summarize(raw: AndroidRawContext): LocalContextSummaryDto {
        val coarseLat = floor(raw.latitude * 100.0) / 100.0
        val coarseLon = floor(raw.longitude * 100.0) / 100.0
        val entropyScore = (
            raw.ble.entropy01 * 0.60 +
                (raw.ble.observationCount.coerceAtMost(50) / 50.0) * 0.25 +
                (raw.ble.distinctVendorBuckets.coerceAtMost(10) / 10.0) * 0.15
            ).coerceIn(0.0, 1.0)
        val summary = LocalContextSummaryDto(
            coarseCell = "cell:${"%.2f".format(coarseLat)}:${"%.2f".format(coarseLon)}",
            timeBucket = "t:${raw.timestampSeconds / 900}",
            rfEntropyBucket = ceil(entropyScore * 5).toInt().coerceIn(0, 5),
            locationConsistency = raw.locationConsistency.coerceIn(0.0, 1.0),
            kAnonymity = raw.nearbyPopulationHint.coerceAtLeast(0),
            physicalAssurance = PhysicalAssuranceDto(
                relayResistance = estimateRelayResistance(raw.ble, raw.activeChallenge),
                clusterConfidence = estimateClusterConfidence(raw.ble),
                platformReliability = estimatePlatformReliability(raw.ble, raw.observationMode),
                hardwareBackedKey = raw.hardwareBackedKey,
                activeChallenge = raw.activeChallenge,
                observationMode = raw.observationMode,
            ),
        )
        summary.validatePublicSafe()
        return summary
    }

    private fun estimateRelayResistance(ble: BleScanSummary, activeChallenge: Boolean): Double {
        val spreadFactor = (ble.rssiSpread.coerceAtMost(60) / 60.0)
        val countFactor = (ble.observationCount.coerceAtMost(40) / 40.0)
        val challengeFactor = if (activeChallenge) 0.25 else 0.0
        return (spreadFactor * 0.45 + countFactor * 0.30 + challengeFactor).coerceIn(0.0, 1.0)
    }

    private fun estimateClusterConfidence(ble: BleScanSummary): Double {
        val vendorDiversity = (ble.distinctVendorBuckets.coerceAtMost(8) / 8.0)
        val entropy = ble.entropy01.coerceIn(0.0, 1.0)
        return (vendorDiversity * 0.55 + entropy * 0.45).coerceIn(0.0, 1.0)
    }

    private fun estimatePlatformReliability(ble: BleScanSummary, observationMode: String): Double {
        if (ble.permissionLimited) return 0.0
        val windowFactor = (ble.scanWindowMillis.coerceAtMost(10_000L) / 10_000.0)
        val modeFactor = when (observationMode) {
            "foreground_active" -> 0.35
            "stationary_node" -> 0.45
            "hardware_lab" -> 0.50
            "qr_nfc_fallback" -> 0.25
            else -> 0.10
        }
        return (windowFactor * 0.65 + modeFactor).coerceIn(0.0, 1.0)
    }
}
