import Foundation

enum StationaryIngestKind: String {
    case receipt
    case echeck
    case calibration

    var path: String {
        switch self {
        case .receipt:
            return "/ingest/receipt"
        case .echeck:
            return "/ingest/echeck"
        case .calibration:
            return "/ingest/calibration"
        }
    }
}

struct StationaryRelayEndpoint: Equatable {
    let baseURL: URL
    let pairingToken: String?
    let maxRetries: Int
    let initialBackoffMillis: Int

    init(baseURL: URL, pairingToken: String? = nil, maxRetries: Int = 3, initialBackoffMillis: Int = 500) {
        self.baseURL = baseURL
        self.pairingToken = pairingToken
        self.maxRetries = maxRetries
        self.initialBackoffMillis = initialBackoffMillis
    }

    var statusURL: URL {
        baseURL.appending(path: "status")
    }

    func ingestURL(kind: StationaryIngestKind) -> URL {
        baseURL.appending(path: kind.path.trimmingCharacters(in: CharacterSet(charactersIn: "/")))
    }

    func requestHeaders() -> [String: String] {
        guard let pairingToken else {
            return [:]
        }
        return ["X-ShakeCheck-Token": pairingToken]
    }

    func validatePrivacySafe() throws {
        let value = baseURL.absoluteString.lowercased()
        for marker in ["raw_gps", "raw_ble", "mac_address", "social_graph"] {
            if value.contains(marker) {
                throw StationaryRelayError.privacyUnsafeEndpoint(marker)
            }
        }
        if let pairingToken {
            if pairingToken.count < 12 {
                throw StationaryRelayError.weakPairingToken
            }
            let lowered = pairingToken.lowercased()
            if lowered.contains("raw_gps") || lowered.contains("ble_mac") {
                throw StationaryRelayError.privacyUnsafeEndpoint("pairing_token")
            }
        }
        if !(0...8).contains(maxRetries) {
            throw StationaryRelayError.invalidRetryPolicy
        }
        if !(100...60_000).contains(initialBackoffMillis) {
            throw StationaryRelayError.invalidRetryPolicy
        }
    }
}

enum StationaryRelayError: Error, Equatable {
    case privacyUnsafeEndpoint(String)
    case weakPairingToken
    case invalidRetryPolicy
}

struct ReceiptIngestPayload: Codable, Equatable {
    let eventId: String
    let nullifier: String

    enum CodingKeys: String, CodingKey {
        case eventId = "event_id"
        case nullifier
    }
}

struct ECheckIngestPayload: Codable, Equatable {
    let issuerId: String
    let serial: Int
    let amount: Double
    let nullifier: String

    enum CodingKeys: String, CodingKey {
        case issuerId = "issuer_id"
        case serial
        case amount
        case nullifier
    }
}

struct CalibrationIngestPayload: Codable, Equatable {
    let sessionId: String
    let environmentGroup: String
    let relayResistance: Double
    let verdict: String

    enum CodingKeys: String, CodingKey {
        case sessionId = "session_id"
        case environmentGroup = "environment_group"
        case relayResistance = "relay_resistance"
        case verdict
    }
}
