from __future__ import annotations

import unittest

from shakecheck_sim.blind_treasure import (
    TreasureDevice,
    TreasureEncounter,
    create_treasure_epoch,
    evaluate_treasure_encounter,
    treasure_commitment,
)


class BlindTreasureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.devices = (
            TreasureDevice("a", "person-a", b"a-secret"),
            TreasureDevice("b", "person-b", b"b-secret"),
            TreasureDevice("c", "person-c", b"c-secret"),
        )
        self.epoch = create_treasure_epoch(self.devices, epoch_id="epoch-1", seed=3)

    def test_epoch_commitment_matches_only_hidden_device_pseudonym(self) -> None:
        hidden = next(device for device in self.devices if device.device_id == self.epoch.hidden_treasure_device_id)
        non_hidden = next(device for device in self.devices if device.device_id != hidden.device_id)

        self.assertEqual(
            treasure_commitment(hidden.pseudonym(self.epoch.epoch_id), self.epoch.epoch_salt),
            self.epoch.commitment,
        )
        self.assertNotEqual(
            treasure_commitment(non_hidden.pseudonym(self.epoch.epoch_id), self.epoch.epoch_salt),
            self.epoch.commitment,
        )

    def test_matching_encounter_gets_reward(self) -> None:
        hidden = next(device for device in self.devices if device.device_id == self.epoch.hidden_treasure_device_id)
        match = evaluate_treasure_encounter(
            self.epoch,
            TreasureEncounter(
                finder_id="finder",
                peer_pseudonym=hidden.pseudonym(self.epoch.epoch_id),
                seconds_after_epoch=60,
                rank=1,
                physical_score=0.9,
            ),
        )

        self.assertTrue(match.matched)
        self.assertGreater(match.reward, 0)

    def test_matching_commitment_with_weak_physical_score_is_rejected(self) -> None:
        hidden = next(device for device in self.devices if device.device_id == self.epoch.hidden_treasure_device_id)
        match = evaluate_treasure_encounter(
            self.epoch,
            TreasureEncounter(
                finder_id="finder",
                peer_pseudonym=hidden.pseudonym(self.epoch.epoch_id),
                seconds_after_epoch=60,
                rank=1,
                physical_score=0.3,
            ),
        )

        self.assertFalse(match.matched)
        self.assertEqual(match.reward, 0)

    def test_later_rank_reward_decays(self) -> None:
        hidden = next(device for device in self.devices if device.device_id == self.epoch.hidden_treasure_device_id)
        first = evaluate_treasure_encounter(
            self.epoch,
            TreasureEncounter("first", hidden.pseudonym(self.epoch.epoch_id), 60, 1, 0.9),
        )
        later = evaluate_treasure_encounter(
            self.epoch,
            TreasureEncounter("later", hidden.pseudonym(self.epoch.epoch_id), 600, 3, 0.9),
        )

        self.assertGreater(first.reward, later.reward)


if __name__ == "__main__":
    unittest.main()
