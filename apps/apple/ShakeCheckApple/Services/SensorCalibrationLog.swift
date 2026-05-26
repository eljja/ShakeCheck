import Foundation

struct SensorCalibrationRow: Equatable {
    let sessionId: String
    let label: String
    let distanceM: Double
    let claimedDistanceM: Double
    let rssiDbm: Int
    let latencyMs: Double
    let activeChallenge: Bool
    let environmentGroup: String

    static let csvHeader = "session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge,environment_group"

    var csvLine: String {
        [
            sessionId,
            label,
            String(distanceM),
            String(claimedDistanceM),
            String(rssiDbm),
            String(latencyMs),
            String(activeChallenge),
            environmentGroup
        ].map(Self.sanitize).joined(separator: ",")
    }

    private static func sanitize(_ value: String) -> String {
        value
            .replacingOccurrences(of: ",", with: "_")
            .replacingOccurrences(of: "\n", with: "_")
            .replacingOccurrences(of: "\r", with: "_")
    }
}

struct SensorCalibrationLog {
    static func csv(rows: [SensorCalibrationRow]) -> String {
        ([SensorCalibrationRow.csvHeader] + rows.map(\.csvLine)).joined(separator: "\n")
    }
}
