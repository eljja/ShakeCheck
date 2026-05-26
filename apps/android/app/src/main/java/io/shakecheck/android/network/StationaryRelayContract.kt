package io.shakecheck.android.network

enum class StationaryIngestKind(val path: String) {
    RECEIPT("/ingest/receipt"),
    ECHECK("/ingest/echeck"),
    CALIBRATION("/ingest/calibration"),
}

data class StationaryRelayEndpoint(
    val baseUrl: String,
) {
    fun statusUrl(): String = "${baseUrl.trimEnd('/')}/status"

    fun ingestUrl(kind: StationaryIngestKind): String = "${baseUrl.trimEnd('/')}${kind.path}"

    fun validatePrivacySafe() {
        val lowered = baseUrl.lowercase()
        require(!lowered.contains("raw_gps"))
        require(!lowered.contains("raw_ble"))
        require(!lowered.contains("mac_address"))
        require(!lowered.contains("social_graph"))
    }
}
