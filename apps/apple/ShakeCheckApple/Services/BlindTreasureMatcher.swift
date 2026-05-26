import CryptoKit
import Foundation

struct TreasureEpoch: Equatable {
    let epochId: String
    let epochSalt: String
    let commitment: String
    let rewardBudget: Double
}

struct TreasureMatchResult: Equatable {
    let matched: Bool
    let reward: Double
    let reason: String
}

struct BlindTreasureMatcher {
    func evaluate(
        epoch: TreasureEpoch,
        peerPseudonym: String,
        physicalScore: Double,
        rank: Int,
        secondsAfterFirst: TimeInterval
    ) -> TreasureMatchResult {
        guard Self.sha256("\(peerPseudonym):\(epoch.epochSalt)") == epoch.commitment else {
            return TreasureMatchResult(matched: false, reward: 0, reason: "commitment_mismatch")
        }
        guard physicalScore >= 0.75 else {
            return TreasureMatchResult(matched: false, reward: 0, reason: "physical_score_pending")
        }
        let safeRank = max(1, rank)
        let rankDecay = exp(-0.35 * Double(safeRank - 1))
        let timeDecay = exp(-(max(0, secondsAfterFirst) / 60.0) * 0.0231)
        return TreasureMatchResult(
            matched: true,
            reward: epoch.rewardBudget * rankDecay * timeDecay,
            reason: "blind_treasure_bingo"
        )
    }

    static func sha256(_ input: String) -> String {
        let digest = SHA256.hash(data: Data(input.utf8))
        return digest.map { String(format: "%02x", $0) }.joined()
    }
}
