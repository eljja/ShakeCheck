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
        )
        summary.validatePublicSafe()
        return summary
    }
}

