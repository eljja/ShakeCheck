package io.shakecheck.android.ble

import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

data class ActiveEncounterChallenge(
    val protocolVersion: String = "shakecheck-challenge-v0",
    val epochId: String,
    val initiatorPseudonym: String,
    val responderPseudonym: String,
    val nonce: String,
    val issuedAtMillis: Long,
    val expiresAtMillis: Long,
    val maxRoundTripMillis: Long = 750L,
) {
    init {
        require(protocolVersion == "shakecheck-challenge-v0") { "unsupported challenge protocol" }
        require(epochId.isNotBlank()) { "epochId is required" }
        require(initiatorPseudonym.isHex(minLength = 16)) { "initiatorPseudonym must be hex" }
        require(responderPseudonym.isHex(minLength = 16)) { "responderPseudonym must be hex" }
        require(nonce.isHex(minLength = 32)) { "nonce must be at least 16 bytes of hex" }
        require(expiresAtMillis > issuedAtMillis) { "expiresAtMillis must be after issuedAtMillis" }
        require(maxRoundTripMillis in 100L..10_000L) { "maxRoundTripMillis must be between 100 and 10000" }
        validatePublicSafe(protocolVersion)
        validatePublicSafe(epochId)
        validatePublicSafe(initiatorPseudonym)
        validatePublicSafe(responderPseudonym)
    }

    fun toWireMap(): Map<String, Any> = mapOf(
        "protocol_version" to protocolVersion,
        "epoch_id" to epochId,
        "initiator_pseudonym" to initiatorPseudonym,
        "responder_pseudonym" to responderPseudonym,
        "nonce" to nonce,
        "issued_at_ms" to issuedAtMillis,
        "expires_at_ms" to expiresAtMillis,
        "max_round_trip_ms" to maxRoundTripMillis,
    )
}

data class ActiveEncounterChallengeResponse(
    val protocolVersion: String = "shakecheck-challenge-response-v0",
    val challengeNonce: String,
    val responderPseudonym: String,
    val responseMac: String,
    val respondedAtMillis: Long,
) {
    init {
        require(protocolVersion == "shakecheck-challenge-response-v0") { "unsupported challenge response protocol" }
        require(challengeNonce.isHex(minLength = 32)) { "challengeNonce must be at least 16 bytes of hex" }
        require(responderPseudonym.isHex(minLength = 16)) { "responderPseudonym must be hex" }
        require(responseMac.isHex(exactLength = 64)) { "responseMac must be sha256 hex" }
        validatePublicSafe(protocolVersion)
        validatePublicSafe(responderPseudonym)
    }

    fun toWireMap(): Map<String, Any> = mapOf(
        "protocol_version" to protocolVersion,
        "challenge_nonce" to challengeNonce,
        "responder_pseudonym" to responderPseudonym,
        "response_mac" to responseMac,
        "responded_at_ms" to respondedAtMillis,
    )
}

data class ActiveEncounterReceipt(
    val challenge: ActiveEncounterChallenge,
    val response: ActiveEncounterChallengeResponse,
    val roundTripMillis: Long,
    val accepted: Boolean,
    val reason: String,
)

object ActiveEncounterChallengeEngine {
    fun respond(
        challenge: ActiveEncounterChallenge,
        sessionSecret: ByteArray,
        respondedAtMillis: Long,
    ): ActiveEncounterChallengeResponse {
        require(sessionSecret.size >= 16) { "sessionSecret must be at least 16 bytes" }
        return ActiveEncounterChallengeResponse(
            challengeNonce = challenge.nonce,
            responderPseudonym = challenge.responderPseudonym,
            responseMac = mac(challenge, sessionSecret),
            respondedAtMillis = respondedAtMillis,
        )
    }

    fun verify(
        challenge: ActiveEncounterChallenge,
        response: ActiveEncounterChallengeResponse,
        sessionSecret: ByteArray,
        observedAtMillis: Long,
    ): ActiveEncounterReceipt {
        val roundTrip = observedAtMillis - challenge.issuedAtMillis
        val reason = when {
            observedAtMillis > challenge.expiresAtMillis -> "expired"
            roundTrip < 0 -> "clock_inconsistent"
            roundTrip > challenge.maxRoundTripMillis -> "round_trip_too_slow"
            response.challengeNonce != challenge.nonce -> "nonce_mismatch"
            response.responderPseudonym != challenge.responderPseudonym -> "responder_mismatch"
            mac(challenge, sessionSecret) != response.responseMac -> "mac_mismatch"
            else -> "accepted"
        }
        return ActiveEncounterReceipt(
            challenge = challenge,
            response = response,
            roundTripMillis = roundTrip,
            accepted = reason == "accepted",
            reason = reason,
        )
    }

    private fun mac(challenge: ActiveEncounterChallenge, sessionSecret: ByteArray): String {
        val message = listOf(
            challenge.protocolVersion,
            challenge.epochId,
            challenge.initiatorPseudonym,
            challenge.responderPseudonym,
            challenge.nonce,
        ).joinToString("|")
        val hmac = Mac.getInstance("HmacSHA256")
        hmac.init(SecretKeySpec(sessionSecret, "HmacSHA256"))
        return hmac.doFinal(message.encodeToByteArray()).joinToString("") { "%02x".format(it) }
    }
}

private fun String.isHex(minLength: Int = 0, exactLength: Int? = null): Boolean {
    if (exactLength != null && length != exactLength) return false
    if (length < minLength || length % 2 != 0) return false
    return all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }
}
