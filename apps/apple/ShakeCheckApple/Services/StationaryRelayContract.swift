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

    init(baseURL: URL, pairingToken: String? = nil) {
        self.baseURL = baseURL
        self.pairingToken = pairingToken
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
    }
}

enum StationaryRelayError: Error, Equatable {
    case privacyUnsafeEndpoint(String)
    case weakPairingToken
}
