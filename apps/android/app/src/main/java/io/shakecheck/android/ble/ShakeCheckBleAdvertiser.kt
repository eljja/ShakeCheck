package io.shakecheck.android.ble

import java.security.MessageDigest

data class ShakeBeaconFrameDto(
    val protocolVersion: String,
    val epochId: String,
    val rotatingPseudonym: String,
    val capabilities: Set<String>,
    val notBeforeMillis: Long,
    val notAfterMillis: Long,
) {
    init {
        require(protocolVersion.isNotBlank()) { "protocolVersion is required" }
        require(epochId.isNotBlank()) { "epochId is required" }
        require(rotatingPseudonym.length >= 16) { "rotatingPseudonym is too short" }
        require(rotatingPseudonym.length % 2 == 0 && rotatingPseudonym.all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) {
            "rotatingPseudonym must be hex"
        }
        require(notAfterMillis > notBeforeMillis) { "notAfterMillis must be after notBeforeMillis" }
        validatePublicSafe(protocolVersion)
        validatePublicSafe(epochId)
        validatePublicSafe(rotatingPseudonym)
        capabilities.forEach(::validatePublicSafe)
    }

    /**
     * BLE legacy advertisements are tiny. The full frame is exchanged after
     * contact; this compact beacon only enables privacy-safe discovery.
     */
    fun toCompactServiceData(): ByteArray {
        val pseudonymBytes = rotatingPseudonym.take(16).decodeHex()
        val epochHash = sha256(epochId.encodeToByteArray()).take(4).toByteArray()
        return byteArrayOf('S'.code.toByte(), 'C'.code.toByte(), 0) +
            pseudonymBytes +
            epochHash +
            byteArrayOf(capabilityMask().toByte())
    }

    fun publicFields(): Map<String, Any> = mapOf(
        "protocol_version" to protocolVersion,
        "epoch_id" to epochId,
        "rotating_pseudonym" to rotatingPseudonym,
        "capabilities" to capabilities.sorted(),
        "not_before_ms" to notBeforeMillis,
        "not_after_ms" to notAfterMillis,
    )

    private fun capabilityMask(): Int {
        var mask = 0
        if ("hunt" in capabilities) mask = mask or 1
        if ("witness" in capabilities) mask = mask or 2
        if ("local_relay" in capabilities) mask = mask or 4
        return mask
    }
}

data class AdvertiseResult(
    val started: Boolean,
    val reason: String,
)

interface ShakeCheckBleAdvertiser {
    suspend fun advertise(frame: ShakeBeaconFrameDto, durationMillis: Long): AdvertiseResult
}

class NoopBleAdvertiser : ShakeCheckBleAdvertiser {
    override suspend fun advertise(frame: ShakeBeaconFrameDto, durationMillis: Long): AdvertiseResult {
        frame.publicFields()
        return AdvertiseResult(started = false, reason = "noop")
    }
}

internal fun validatePublicSafe(value: String) {
    val lowered = value.lowercase()
    val forbidden = listOf(
        "raw_gps",
        "raw_ble",
        "raw_wifi",
        "ble_mac",
        "wifi_mac",
        "mac_address",
        "device_mac",
        "bssid",
        "ssid",
        "social_graph",
        "device_imei",
        "latitude",
        "longitude",
    )
    forbidden.forEach { marker ->
        require(marker !in lowered) { "public beacon field leaks forbidden marker: $marker" }
    }
}

private fun String.decodeHex(): ByteArray {
    require(length % 2 == 0) { "hex length must be even" }
    return chunked(2).map { it.toInt(16).toByte() }.toByteArray()
}

private fun sha256(bytes: ByteArray): List<Byte> =
    MessageDigest.getInstance("SHA-256").digest(bytes).toList()
