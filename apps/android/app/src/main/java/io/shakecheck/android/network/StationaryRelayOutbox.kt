package io.shakecheck.android.network

data class QueuedRelayRequest(
    val id: String,
    val kind: StationaryIngestKind,
    val payload: Map<String, Any>,
    val attempts: Int = 0,
    val nextAttemptAtMillis: Long = 0,
)

data class RelayRetryPolicy(
    val maxAttempts: Int = 4,
    val initialBackoffMillis: Long = 500,
    val maxBackoffMillis: Long = 60_000,
) {
    fun validate() {
        require(maxAttempts in 1..9)
        require(initialBackoffMillis in 100..maxBackoffMillis)
        require(maxBackoffMillis <= 300_000)
    }

    fun shouldRetry(status: StationaryRelayStatus, attempts: Int): Boolean {
        validate()
        return status in setOf(StationaryRelayStatus.RATE_LIMITED, StationaryRelayStatus.NETWORK_ERROR) &&
            attempts < maxAttempts
    }

    fun delayMillis(attempts: Int): Long {
        validate()
        val multiplier = 1L shl attempts.coerceAtMost(20)
        return (initialBackoffMillis * multiplier).coerceAtMost(maxBackoffMillis)
    }
}

class StationaryRelayOutbox(
    private val retryPolicy: RelayRetryPolicy = RelayRetryPolicy(),
    private val maxQueueSize: Int = 256,
) {
    private val queue = ArrayDeque<QueuedRelayRequest>()

    val size: Int
        get() = queue.size

    fun enqueue(request: QueuedRelayRequest) {
        require(maxQueueSize > 0)
        if (queue.any { it.id == request.id }) return
        while (queue.size >= maxQueueSize) {
            queue.removeFirst()
        }
        queue.addLast(request)
    }

    fun onResult(request: QueuedRelayRequest, result: StationaryRelayResult, nowMillis: Long) {
        queue.removeAll { it.id == request.id }
        if (!retryPolicy.shouldRetry(result.status, request.attempts + 1)) {
            return
        }
        enqueue(
            request.copy(
                attempts = request.attempts + 1,
                nextAttemptAtMillis = nowMillis + retryPolicy.delayMillis(request.attempts),
            )
        )
    }

    fun due(nowMillis: Long): List<QueuedRelayRequest> =
        queue.filter { it.nextAttemptAtMillis <= nowMillis }
}
