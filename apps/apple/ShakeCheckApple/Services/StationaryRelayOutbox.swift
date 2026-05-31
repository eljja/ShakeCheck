import Foundation

struct QueuedRelayRequest: Equatable, Identifiable {
    let id: String
    let kind: StationaryIngestKind
    let payload: Data
    var attempts: Int
    var nextAttemptAt: Date
}

struct RelayRetryPolicy: Equatable {
    let maxAttempts: Int
    let initialBackoffMillis: Int
    let maxBackoffMillis: Int

    init(maxAttempts: Int = 4, initialBackoffMillis: Int = 500, maxBackoffMillis: Int = 60_000) {
        self.maxAttempts = maxAttempts
        self.initialBackoffMillis = initialBackoffMillis
        self.maxBackoffMillis = maxBackoffMillis
    }

    func validate() throws {
        guard (1...9).contains(maxAttempts),
              initialBackoffMillis >= 100,
              initialBackoffMillis <= maxBackoffMillis,
              maxBackoffMillis <= 300_000 else {
            throw StationaryRelayError.invalidRetryPolicy
        }
    }

    func shouldRetry(status: StationaryRelayStatus, attempts: Int) -> Bool {
        guard (try? validate()) != nil else { return false }
        return [.rateLimited, .networkError].contains(status) && attempts < maxAttempts
    }

    func delayMillis(attempts: Int) -> Int {
        let multiplier = 1 << min(attempts, 20)
        return min(initialBackoffMillis * multiplier, maxBackoffMillis)
    }
}

struct StationaryRelayOutbox {
    private(set) var queue: [QueuedRelayRequest] = []
    var retryPolicy = RelayRetryPolicy()
    var maxQueueSize = 256

    mutating func enqueue(_ request: QueuedRelayRequest) {
        guard maxQueueSize > 0 else { return }
        if queue.contains(where: { $0.id == request.id }) {
            return
        }
        while queue.count >= maxQueueSize {
            queue.removeFirst()
        }
        queue.append(request)
    }

    mutating func onResult(request: QueuedRelayRequest, result: StationaryRelayResult, now: Date) {
        queue.removeAll { $0.id == request.id }
        let nextAttempts = request.attempts + 1
        guard retryPolicy.shouldRetry(status: result.status, attempts: nextAttempts) else {
            return
        }
        var retry = request
        retry.attempts = nextAttempts
        retry.nextAttemptAt = now.addingTimeInterval(Double(retryPolicy.delayMillis(attempts: request.attempts)) / 1000.0)
        enqueue(retry)
    }

    func due(now: Date) -> [QueuedRelayRequest] {
        queue.filter { $0.nextAttemptAt <= now }
    }
}
