package io.shakecheck.android.logs

data class SensorCalibrationRow(
    val sessionId: String,
    val label: String,
    val distanceM: Double,
    val claimedDistanceM: Double,
    val rssiDbm: Int,
    val latencyMs: Double,
    val activeChallenge: Boolean,
    val environmentGroup: String,
) {
    fun toCsvLine(): String = listOf(
        sessionId,
        label,
        distanceM.toString(),
        claimedDistanceM.toString(),
        rssiDbm.toString(),
        latencyMs.toString(),
        activeChallenge.toString(),
        environmentGroup,
    ).joinToString(",") { sanitizeCsv(it) }

    private fun sanitizeCsv(value: String): String = value
        .replace(",", "_")
        .replace("\n", "_")
        .replace("\r", "_")
}

object SensorLogExporter {
    const val HEADER: String =
        "session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge,environment_group"

    fun toCsv(rows: List<SensorCalibrationRow>): String =
        (listOf(HEADER) + rows.map { it.toCsvLine() }).joinToString("\n")
}
