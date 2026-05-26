package io.shakecheck.android.network

data class HandheldServerState(
    val manifest: ShakeCheckNodeManifest,
    val huntEnabled: Boolean,
    val witnessEnabled: Boolean,
    val localRelayEnabled: Boolean,
    val connectedPeers: Int,
    val pendingReceipts: Int,
) {
    val canParticipateInHunt: Boolean
        get() = huntEnabled && witnessEnabled && manifest.modes.contains(ShakeCheckNodeMode.HUNT)

    val shouldShowSafetyWarning: Boolean
        get() = connectedPeers == 0 || !witnessEnabled

    companion object {
        fun default(nodeId: String): HandheldServerState = HandheldServerState(
            manifest = ShakeCheckNodeManifest(nodeId = nodeId),
            huntEnabled = true,
            witnessEnabled = true,
            localRelayEnabled = false,
            connectedPeers = 0,
            pendingReceipts = 0,
        )
    }
}
