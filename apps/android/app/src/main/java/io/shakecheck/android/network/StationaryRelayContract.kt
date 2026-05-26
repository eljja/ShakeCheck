package io.shakecheck.android.network

enum class StationaryIngestKind(val path: String) {
    RECEIPT("/ingest/receipt"),
    ECHECK("/ingest/echeck"),
    CALIBRATION("/ingest/calibration"),
}

const val SHAKECHECK_PAIRING_TOKEN_HEADER = "X-ShakeCheck-Token"

data class StationaryRelayEndpoint(
    val baseUrl: String,
    val pairingToken: String? = null,
) {
    fun statusUrl(): String = "${baseUrl.trimEnd('/')}/status"

    fun ingestUrl(kind: StationaryIngestKind): String = "${baseUrl.trimEnd('/')}${kind.path}"

    fun requestHeaders(): Map<String, String> =
        pairingToken?.let { mapOf(SHAKECHECK_PAIRING_TOKEN_HEADER to it) } ?: emptyMap()

    fun validatePrivacySafe() {
        val lowered = baseUrl.lowercase()
        require(!lowered.contains("raw_gps"))
        require(!lowered.contains("raw_ble"))
        require(!lowered.contains("mac_address"))
        require(!lowered.contains("social_graph"))
        pairingToken?.let {
            require(it.length >= 12)
            require(!it.lowercase().contains("raw_gps"))
            require(!it.lowercase().contains("ble_mac"))
        }
    }
}
