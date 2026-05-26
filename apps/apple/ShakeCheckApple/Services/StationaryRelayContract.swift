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

    var statusURL: URL {
        baseURL.appending(path: "status")
    }

    func ingestURL(kind: StationaryIngestKind) -> URL {
        baseURL.appending(path: kind.path.trimmingCharacters(in: CharacterSet(charactersIn: "/")))
    }

    func validatePrivacySafe() throws {
        let value = baseURL.absoluteString.lowercased()
        for marker in ["raw_gps", "raw_ble", "mac_address", "social_graph"] {
            if value.contains(marker) {
                throw StationaryRelayError.privacyUnsafeEndpoint(marker)
            }
        }
    }
}

enum StationaryRelayError: Error, Equatable {
    case privacyUnsafeEndpoint(String)
}
