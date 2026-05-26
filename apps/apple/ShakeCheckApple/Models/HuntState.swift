import Foundation

struct HuntState: Equatable {
    var nearbyPeers: Int
    var pendingReceipts: Int
    var bingoCount: Int
    var physicalScore: Double

    var canHunt: Bool {
        physicalScore >= 0.75
    }

    static let preview = HuntState(
        nearbyPeers: 4,
        pendingReceipts: 1,
        bingoCount: 0,
        physicalScore: 0.82
    )
}
