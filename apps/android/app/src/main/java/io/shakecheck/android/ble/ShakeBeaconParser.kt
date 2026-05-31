package io.shakecheck.android.ble

data class ParsedShakeBeacon(
    val rotatingPseudonymPrefix: String,
    val epochHashHex: String,
    val capabilities: Set<String>,
)

object ShakeBeaconParser {
    private const val MIN_COMPACT_FRAME_BYTES = 16

    fun parseCompactServiceData(data: ByteArray?): ParsedShakeBeacon? {
        if (data == null || data.size < MIN_COMPACT_FRAME_BYTES) {
            return null
        }
        if (data[0] != 'S'.code.toByte() || data[1] != 'C'.code.toByte()) {
            return null
        }
        val version = data[2].toInt()
        if (version != 0) {
            return null
        }
        val pseudonymPrefix = data.copyOfRange(3, 11).toHex()
        val epochHashHex = data.copyOfRange(11, 15).toHex()
        return ParsedShakeBeacon(
            rotatingPseudonymPrefix = pseudonymPrefix,
            epochHashHex = epochHashHex,
            capabilities = decodeCapabilities(data[15].toInt()),
        )
    }

    private fun decodeCapabilities(mask: Int): Set<String> = buildSet {
        if (mask and 1 != 0) add("hunt")
        if (mask and 2 != 0) add("witness")
        if (mask and 4 != 0) add("local_relay")
    }
}

private fun ByteArray.toHex(): String = joinToString("") { "%02x".format(it) }
