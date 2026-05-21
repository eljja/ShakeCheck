from __future__ import annotations

import unittest

from shakecheck_sim.campaigns import DEFAULT_CAMPAIGNS, apply_campaigns
from shakecheck_sim.scenarios import SCENARIOS


class CampaignTests(unittest.TestCase):
    def test_campaigns_expand_scenarios_without_changing_count(self) -> None:
        expanded = apply_campaigns(SCENARIOS[:2])
        self.assertEqual(set(expanded), {campaign.name for campaign in DEFAULT_CAMPAIGNS})
        self.assertTrue(all(len(scenarios) == 2 for scenarios in expanded.values()))

    def test_background_campaign_forces_ios_background_profile(self) -> None:
        expanded = apply_campaigns(SCENARIOS[:1])
        scenario = expanded["background_only"][0]
        self.assertEqual(scenario.platform_profile, "ios_background")


if __name__ == "__main__":
    unittest.main()
