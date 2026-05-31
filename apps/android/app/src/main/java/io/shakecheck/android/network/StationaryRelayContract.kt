package io.shakecheck.android.network

enum class StationaryIngestKind(val path: String) {
    RECEIPT("/ingest/receipt"),
    ECHECK("/ingest/echeck"),
    CALIBRATION("/ingest/calibration"),
    CHALLENGE("/ingest/challenge"),
}

const val SHAKECHECK_PAIRING_TOKEN_HEADER = "X-ShakeCheck-Token"

data class StationaryRelayEndpoint(
    val baseUrl: String,
    val pairingToken: String? = null,
    val maxRetries: Int = 3,
    val initialBackoffMillis: Long = 500,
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
        require(maxRetries in 0..8)
        require(initialBackoffMillis in 100..60_000)
    }
}

data class StationaryPairingPayload(
    val nodeId: String,
    val baseUrl: String,
    val ingestToken: String,
    val expiresAtUnix: Long,
    val protocolVersion: String = "shakecheck-app-v0",
) {
    fun toEndpoint(nowUnix: Long): StationaryRelayEndpoint {
        require(expiresAtUnix > nowUnix)
        return StationaryRelayEndpoint(baseUrl = baseUrl, pairingToken = ingestToken)
    }
}

data class ReceiptIngestPayload(
    val eventId: String,
    val nullifier: String,
) {
    fun toWireMap(): Map<String, Any> = mapOf(
        "event_id" to eventId,
        "nullifier" to nullifier,
    )
}

data class ECheckIngestPayload(
    val issuerId: String,
    val serial: Long,
    val amount: Double,
    val nullifier: String,
) {
    fun toWireMap(): Map<String, Any> = mapOf(
        "issuer_id" to issuerId,
        "serial" to serial,
        "amount" to amount,
        "nullifier" to nullifier,
    )
}

data class CalibrationIngestPayload(
    val sessionId: String,
    val environmentGroup: String,
    val relayResistance: Double,
    val verdict: String,
) {
    fun toWireMap(): Map<String, Any> = mapOf(
        "session_id" to sessionId,
        "environment_group" to environmentGroup,
        "relay_resistance" to relayResistance,
        "verdict" to verdict,
    )
}

data class ChallengeIngestPayload(
    val challengeId: String,
    val nullifier: String,
    val roundTripMillis: Long,
    val accepted: Boolean,
    val reason: String,
) {
    fun toWireMap(): Map<String, Any> = mapOf(
        "challenge_id" to challengeId,
        "nullifier" to nullifier,
        "round_trip_ms" to roundTripMillis,
        "accepted" to accepted,
        "reason" to reason,
    )
}
