import Foundation

enum StationaryRelayStatus: Equatable {
    case accepted
    case duplicate
    case unauthorized
    case rateLimited
    case rejected
    case networkError
}

struct StationaryRelayResult: Equatable {
    let status: StationaryRelayStatus
    let httpStatus: Int
    let responseBody: String

    var shouldRetry: Bool {
        status == .rateLimited || status == .networkError
    }
}

protocol StationaryRelayClient {
    func post<T: Encodable>(kind: StationaryIngestKind, payload: T) async -> StationaryRelayResult
}

struct URLSessionStationaryRelayClient: StationaryRelayClient {
    let endpoint: StationaryRelayEndpoint
    let session: URLSession

    init(endpoint: StationaryRelayEndpoint, session: URLSession = .shared) {
        self.endpoint = endpoint
        self.session = session
    }

    func post<T: Encodable>(kind: StationaryIngestKind, payload: T) async -> StationaryRelayResult {
        do {
            try endpoint.validatePrivacySafe()
            var request = URLRequest(url: endpoint.ingestURL(kind: kind))
            request.httpMethod = "POST"
            request.setValue("application/json; charset=utf-8", forHTTPHeaderField: "Content-Type")
            for (key, value) in endpoint.requestHeaders() {
                request.setValue(value, forHTTPHeaderField: key)
            }
            request.httpBody = try JSONEncoder().encode(payload)
            let (data, response) = try await session.data(for: request)
            let httpStatus = (response as? HTTPURLResponse)?.statusCode ?? -1
            let body = String(data: data, encoding: .utf8) ?? ""
            return StationaryRelayResult(
                status: classify(httpStatus: httpStatus, body: body),
                httpStatus: httpStatus,
                responseBody: body
            )
        } catch {
            return StationaryRelayResult(
                status: .networkError,
                httpStatus: -1,
                responseBody: String(describing: error)
            )
        }
    }

    private func classify(httpStatus: Int, body: String) -> StationaryRelayStatus {
        switch httpStatus {
        case 202:
            return body.contains("\"duplicate\": true") ? .duplicate : .accepted
        case 401:
            return .unauthorized
        case 429:
            return .rateLimited
        default:
            return .rejected
        }
    }
}
