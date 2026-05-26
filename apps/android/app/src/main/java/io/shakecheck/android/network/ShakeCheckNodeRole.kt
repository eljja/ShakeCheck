package io.shakecheck.android.network

enum class ShakeCheckNodeRole {
    ANDROID_HANDHELD,
}

enum class ShakeCheckNodeMode {
    HUNT,
    WITNESS,
    WALLET,
    LOCAL_RELAY,
}

data class ShakeCheckNodeManifest(
    val nodeId: String,
    val role: ShakeCheckNodeRole = ShakeCheckNodeRole.ANDROID_HANDHELD,
    val modes: Set<ShakeCheckNodeMode> = setOf(
        ShakeCheckNodeMode.HUNT,
        ShakeCheckNodeMode.WITNESS,
        ShakeCheckNodeMode.WALLET,
        ShakeCheckNodeMode.LOCAL_RELAY,
    ),
    val protocolVersion: String = "shakecheck-app-v0",
    val supportsHardwareKey: Boolean = true,
    val supportsActiveChallenge: Boolean = true,
) {
    fun publicPayload(): Map<String, Any> = mapOf(
        "node_id" to nodeId,
        "role" to role.name.lowercase(),
        "modes" to modes.map { it.name.lowercase() },
        "protocol_version" to protocolVersion,
        "supports_hardware_key" to supportsHardwareKey,
        "supports_active_challenge" to supportsActiveChallenge,
        "privacy_policy" to "no_raw_device_location_social",
    )
}
