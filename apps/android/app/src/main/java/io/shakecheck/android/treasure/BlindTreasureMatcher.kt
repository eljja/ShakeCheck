package io.shakecheck.android.treasure

import java.security.MessageDigest
import kotlin.math.exp

data class TreasureEpoch(
    val epochId: String,
    val epochSalt: String,
    val commitment: String,
    val rewardBudget: Double,
)

data class TreasureMatchResult(
    val matched: Boolean,
    val reward: Double,
    val reason: String,
)

class BlindTreasureMatcher {
    fun evaluate(
        epoch: TreasureEpoch,
        peerPseudonym: String,
        physicalScore: Double,
        rank: Int,
        secondsAfterFirst: Long,
    ): TreasureMatchResult {
        if (sha256("$peerPseudonym:${epoch.epochSalt}") != epoch.commitment) {
            return TreasureMatchResult(false, 0.0, "commitment_mismatch")
        }
        if (physicalScore < 0.75) {
            return TreasureMatchResult(false, 0.0, "physical_score_pending")
        }
        val safeRank = rank.coerceAtLeast(1)
        val rankDecay = exp(-0.35 * (safeRank - 1))
        val timeDecay = exp(-(secondsAfterFirst.coerceAtLeast(0) / 60.0) * 0.0231)
        return TreasureMatchResult(
            matched = true,
            reward = epoch.rewardBudget * rankDecay * timeDecay,
            reason = "blind_treasure_bingo",
        )
    }

    private fun sha256(input: String): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(input.toByteArray(Charsets.UTF_8))
        return digest.joinToString("") { "%02x".format(it) }
    }
}
