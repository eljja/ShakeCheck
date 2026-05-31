import CryptoKit
import Foundation

struct ActiveEncounterChallenge: Codable, Equatable {
    let protocolVersion: String
    let epochId: String
    let initiatorPseudonym: String
    let responderPseudonym: String
    let nonce: String
    let issuedAtMillis: Int64
    let expiresAtMillis: Int64
    let maxRoundTripMillis: Int64

    enum CodingKeys: String, CodingKey {
        case protocolVersion = "protocol_version"
        case epochId = "epoch_id"
        case initiatorPseudonym = "initiator_pseudonym"
        case responderPseudonym = "responder_pseudonym"
        case nonce
        case issuedAtMillis = "issued_at_ms"
        case expiresAtMillis = "expires_at_ms"
        case maxRoundTripMillis = "max_round_trip_ms"
    }

    func validate() throws {
        guard protocolVersion == "shakecheck-challenge-v0" else { throw ActiveChallengeError.invalid("unsupported challenge protocol") }
        guard !epochId.isEmpty else { throw ActiveChallengeError.invalid("epochId is required") }
        guard Self.isHex(initiatorPseudonym, minLength: 16) else { throw ActiveChallengeError.invalid("initiatorPseudonym must be hex") }
        guard Self.isHex(responderPseudonym, minLength: 16) else { throw ActiveChallengeError.invalid("responderPseudonym must be hex") }
        guard Self.isHex(nonce, minLength: 32) else { throw ActiveChallengeError.invalid("nonce must be at least 16 bytes of hex") }
        guard expiresAtMillis > issuedAtMillis else { throw ActiveChallengeError.invalid("expiresAtMillis must be after issuedAtMillis") }
        guard (100...10_000).contains(maxRoundTripMillis) else { throw ActiveChallengeError.invalid("maxRoundTripMillis must be between 100 and 10000") }
        try Self.validatePublicSafe(protocolVersion)
        try Self.validatePublicSafe(epochId)
        try Self.validatePublicSafe(initiatorPseudonym)
        try Self.validatePublicSafe(responderPseudonym)
    }

    static func isHex(_ text: String, minLength: Int = 0, exactLength: Int? = nil) -> Bool {
        if let exactLength, text.count != exactLength { return false }
        guard text.count >= minLength, text.count.isMultiple(of: 2) else { return false }
        return text.unicodeScalars.allSatisfy { scalar in
            (48...57).contains(scalar.value) ||
                (65...70).contains(scalar.value) ||
                (97...102).contains(scalar.value)
        }
    }

    static func validatePublicSafe(_ value: String) throws {
        let lowered = value.lowercased()
        let forbidden = [
            "raw_gps",
            "raw_ble",
            "raw_wifi",
            "ble_mac",
            "wifi_mac",
            "mac_address",
            "device_mac",
            "bssid",
            "ssid",
            "social_graph",
            "device_imei",
            "latitude",
            "longitude",
        ]
        if let marker = forbidden.first(where: { lowered.contains($0) }) {
            throw ActiveChallengeError.invalid("public challenge field leaks forbidden marker: \(marker)")
        }
    }
}

struct ActiveEncounterChallengeResponse: Codable, Equatable {
    let protocolVersion: String
    let challengeNonce: String
    let responderPseudonym: String
    let responseMac: String
    let respondedAtMillis: Int64

    enum CodingKeys: String, CodingKey {
        case protocolVersion = "protocol_version"
        case challengeNonce = "challenge_nonce"
        case responderPseudonym = "responder_pseudonym"
        case responseMac = "response_mac"
        case respondedAtMillis = "responded_at_ms"
    }
}

struct ActiveEncounterReceipt: Equatable {
    let challenge: ActiveEncounterChallenge
    let response: ActiveEncounterChallengeResponse
    let roundTripMillis: Int64
    let accepted: Bool
    let reason: String
}

enum ActiveChallengeError: Error, Equatable {
    case invalid(String)
}

enum ActiveEncounterChallengeEngine {
    static func respond(
        challenge: ActiveEncounterChallenge,
        sessionSecret: Data,
        respondedAtMillis: Int64
    ) throws -> ActiveEncounterChallengeResponse {
        try challenge.validate()
        guard sessionSecret.count >= 16 else { throw ActiveChallengeError.invalid("sessionSecret must be at least 16 bytes") }
        return ActiveEncounterChallengeResponse(
            protocolVersion: "shakecheck-challenge-response-v0",
            challengeNonce: challenge.nonce,
            responderPseudonym: challenge.responderPseudonym,
            responseMac: mac(challenge: challenge, sessionSecret: sessionSecret),
            respondedAtMillis: respondedAtMillis
        )
    }

    static func verify(
        challenge: ActiveEncounterChallenge,
        response: ActiveEncounterChallengeResponse,
        sessionSecret: Data,
        observedAtMillis: Int64
    ) throws -> ActiveEncounterReceipt {
        try challenge.validate()
        let roundTrip = observedAtMillis - challenge.issuedAtMillis
        let reason: String
        if observedAtMillis > challenge.expiresAtMillis {
            reason = "expired"
        } else if roundTrip < 0 {
            reason = "clock_inconsistent"
        } else if roundTrip > challenge.maxRoundTripMillis {
            reason = "round_trip_too_slow"
        } else if response.challengeNonce != challenge.nonce {
            reason = "nonce_mismatch"
        } else if response.responderPseudonym != challenge.responderPseudonym {
            reason = "responder_mismatch"
        } else if mac(challenge: challenge, sessionSecret: sessionSecret) != response.responseMac {
            reason = "mac_mismatch"
        } else {
            reason = "accepted"
        }
        return ActiveEncounterReceipt(
            challenge: challenge,
            response: response,
            roundTripMillis: roundTrip,
            accepted: reason == "accepted",
            reason: reason
        )
    }

    private static func mac(challenge: ActiveEncounterChallenge, sessionSecret: Data) -> String {
        let message = [
            challenge.protocolVersion,
            challenge.epochId,
            challenge.initiatorPseudonym,
            challenge.responderPseudonym,
            challenge.nonce,
        ].joined(separator: "|")
        let key = SymmetricKey(data: sessionSecret)
        let digest = HMAC<SHA256>.authenticationCode(for: Data(message.utf8), using: key)
        return digest.map { String(format: "%02x", $0) }.joined()
    }
}
