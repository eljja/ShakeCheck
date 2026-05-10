from __future__ import annotations

import unittest

from shakecheck_sdk import (
    ActionPurpose,
    AuthConfidence,
    LocalContextSummary,
    ShakeIntent,
    build_public_envelope,
    context_score,
    evaluate_action,
    public_envelope_dict,
)


class SDKScoringTests(unittest.TestCase):
    def test_context_score_respects_k_anonymity(self) -> None:
        high = LocalContextSummary("cell", "time", 5, 1.0, 40)
        low = LocalContextSummary("cell", "time", 5, 1.0, 5)
        self.assertGreater(context_score(high), context_score(low))

    def test_evaluate_action_accepts_strong_context(self) -> None:
        intent = ShakeIntent(ActionPurpose.AUTH, 0.0, 0.1, "e1")
        confidence = AuthConfidence(1, 1, 1, 1, 1, 1, 0, 0, 0)
        context = LocalContextSummary("cell", "time", 5, 0.95, 50)
        result = evaluate_action(intent=intent, confidence=confidence, context=context)
        self.assertTrue(result.accepted, result.reasons)

    def test_evaluate_action_rejects_low_privacy_context(self) -> None:
        intent = ShakeIntent(ActionPurpose.AUTH, 0.0, 0.1, "e1")
        confidence = AuthConfidence(1, 1, 1, 1, 1, 1, 0, 0, 0)
        context = LocalContextSummary("cell", "time", 5, 0.95, 3)
        result = evaluate_action(intent=intent, confidence=confidence, context=context)
        self.assertFalse(result.accepted)
        self.assertTrue(any("k-anonymity" in reason for reason in result.reasons))

    def test_public_envelope_dict_is_public_only(self) -> None:
        envelope = build_public_envelope(
            event_id="event",
            purpose=ActionPurpose.AUTH,
            epoch="e1",
            rotating_pseudonym="pid",
            nullifier="null",
            context_commitment="commitment",
            score=0.9,
        )
        payload = public_envelope_dict(envelope)
        self.assertEqual(payload["score_bucket"], "very_high")
        self.assertNotIn("raw_location", payload)


if __name__ == "__main__":
    unittest.main()

