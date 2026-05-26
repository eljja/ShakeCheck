import Foundation

enum AppNodeRole: String, Codable {
    case appleHandheld = "apple_handheld"
}

enum AppNodeMode: String, Codable, CaseIterable {
    case hunt
    case witness
    case wallet
    case localRelay = "local_relay"
}

struct AppNodeManifest: Codable, Equatable {
    let nodeId: String
    let role: AppNodeRole
    let modes: [AppNodeMode]
    let protocolVersion: String
    let supportsHardwareKey: Bool
    let supportsActiveChallenge: Bool
    let privacyPolicy: String

    static func handheld(nodeId: String) -> AppNodeManifest {
        AppNodeManifest(
            nodeId: nodeId,
            role: .appleHandheld,
            modes: [.hunt, .witness, .wallet, .localRelay],
            protocolVersion: "shakecheck-app-v0",
            supportsHardwareKey: true,
            supportsActiveChallenge: true,
            privacyPolicy: "no_raw_device_location_social"
        )
    }
}
