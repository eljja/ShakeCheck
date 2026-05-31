import Foundation

struct ShakeBeaconFrame: Codable, Equatable {
    let protocolVersion: String
    let epochId: String
    let rotatingPseudonym: String
    let capabilities: [String]
    let notBeforeMillis: Int64
    let notAfterMillis: Int64

    enum CodingKeys: String, CodingKey {
        case protocolVersion = "protocol_version"
        case epochId = "epoch_id"
        case rotatingPseudonym = "rotating_pseudonym"
        case capabilities
        case notBeforeMillis = "not_before_ms"
        case notAfterMillis = "not_after_ms"
    }

    func validate() throws {
        guard !protocolVersion.isEmpty else { throw ShakeBeaconError.invalid("protocolVersion is required") }
        guard !epochId.isEmpty else { throw ShakeBeaconError.invalid("epochId is required") }
        guard rotatingPseudonym.count >= 16 else { throw ShakeBeaconError.invalid("rotatingPseudonym is too short") }
        guard Self.isHex(rotatingPseudonym) else { throw ShakeBeaconError.invalid("rotatingPseudonym must be hex") }
        guard notAfterMillis > notBeforeMillis else { throw ShakeBeaconError.invalid("notAfterMillis must be after notBeforeMillis") }
        try Self.validatePublicSafe(protocolVersion)
        try Self.validatePublicSafe(epochId)
        try Self.validatePublicSafe(rotatingPseudonym)
        try capabilities.forEach(Self.validatePublicSafe)
    }

    func compactServiceData() throws -> Data {
        try validate()
        var data = Data([0x53, 0x43, 0x00])
        data.append(Self.hexPrefix(rotatingPseudonym, bytes: 8))
        data.append(Self.fnv1a32(epochId))
        data.append(Self.capabilityMask(capabilities))
        return data
    }

    private static func capabilityMask(_ capabilities: [String]) -> UInt8 {
        var mask: UInt8 = 0
        if capabilities.contains("hunt") { mask |= 1 }
        if capabilities.contains("witness") { mask |= 2 }
        if capabilities.contains("local_relay") { mask |= 4 }
        return mask
    }

    private static func hexPrefix(_ hex: String, bytes: Int) -> Data {
        let prefix = String(hex.prefix(bytes * 2))
        var output = Data()
        var index = prefix.startIndex
        while index < prefix.endIndex {
            let next = prefix.index(index, offsetBy: 2)
            output.append(UInt8(prefix[index..<next], radix: 16) ?? 0)
            index = next
        }
        return output
    }

    private static func isHex(_ text: String) -> Bool {
        guard text.count.isMultiple(of: 2) else { return false }
        return text.unicodeScalars.allSatisfy { scalar in
            (48...57).contains(scalar.value) ||
                (65...70).contains(scalar.value) ||
                (97...102).contains(scalar.value)
        }
    }

    private static func fnv1a32(_ text: String) -> Data {
        var hash: UInt32 = 2_166_136_261
        for byte in text.utf8 {
            hash ^= UInt32(byte)
            hash = hash &* 16_777_619
        }
        return Data([
            UInt8((hash >> 24) & 0xff),
            UInt8((hash >> 16) & 0xff),
            UInt8((hash >> 8) & 0xff),
            UInt8(hash & 0xff),
        ])
    }

    private static func validatePublicSafe(_ value: String) throws {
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
            "uuidstring",
            "cbperipheral",
        ]
        if let marker = forbidden.first(where: { lowered.contains($0) }) {
            throw ShakeBeaconError.invalid("public beacon field leaks forbidden marker: \(marker)")
        }
    }
}

enum ShakeBeaconError: Error, Equatable {
    case invalid(String)
}
