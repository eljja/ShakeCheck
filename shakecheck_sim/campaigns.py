"""Synthetic attack and deployment campaigns for simulator what-if runs."""

from __future__ import annotations

from dataclasses import dataclass, replace

from .scenarios import REGIONS, Scenario


@dataclass(frozen=True)
class SyntheticCampaign:
    name: str
    label: str
    description: str
    p_bad_delta: float = 0.0
    collusion_delta: float = 0.0
    repeat_delta: float = 0.0
    risk_delta: float = 0.0
    amount_multiplier: float = 1.0
    platform_profile: str | None = None
    region_key: str | None = None

    def apply(self, scenario: Scenario) -> Scenario:
        return replace(
            scenario,
            name=scenario.name,
            region=REGIONS[self.region_key] if self.region_key else scenario.region,
            amount=max(0.0, scenario.amount * self.amount_multiplier),
            risk=_clamp(scenario.risk + self.risk_delta),
            p_bad=_clamp(scenario.p_bad + self.p_bad_delta),
            collusion=_clamp(scenario.collusion + self.collusion_delta),
            repeat_count=max(0.0, scenario.repeat_count + self.repeat_delta),
            platform_profile=self.platform_profile or scenario.platform_profile,
        )


DEFAULT_CAMPAIGNS: tuple[SyntheticCampaign, ...] = (
    SyntheticCampaign(
        name="baseline",
        label="Baseline",
        description="Original synthetic deployment assumptions.",
    ),
    SyntheticCampaign(
        name="relay_heavy",
        label="Relay-heavy attack",
        description="Higher bad witness probability and relay pressure across the same regions.",
        p_bad_delta=0.16,
        collusion_delta=0.08,
        risk_delta=0.08,
    ),
    SyntheticCampaign(
        name="cluster_farm",
        label="Cluster farm",
        description="Repeated encounters and same-person multi-device pressure.",
        p_bad_delta=0.08,
        collusion_delta=0.28,
        repeat_delta=4.0,
        risk_delta=0.10,
    ),
    SyntheticCampaign(
        name="background_only",
        label="Background-only mobile",
        description="Forces mobile background assumptions that should rarely produce instant approval.",
        p_bad_delta=0.06,
        collusion_delta=0.05,
        risk_delta=0.08,
        platform_profile="ios_background",
    ),
    SyntheticCampaign(
        name="low_density_bootstrap",
        label="Low-density bootstrap",
        description="Replays the same product flows in sparse regions to expose bootstrap failure.",
        p_bad_delta=0.05,
        risk_delta=0.06,
        region_key="us_midwest",
    ),
    SyntheticCampaign(
        name="ticket_gate",
        label="Ticket gate",
        description="Stationary-node assisted venue entry with active local challenge assumptions.",
        p_bad_delta=-0.02,
        collusion_delta=-0.04,
        risk_delta=-0.06,
        platform_profile="stationary_node",
        amount_multiplier=0.15,
    ),
    SyntheticCampaign(
        name="logistics_checkpoint",
        label="Logistics checkpoint",
        description="QR/NFC plus depot/checkpoint validation for chain-of-custody style receipts.",
        p_bad_delta=0.02,
        collusion_delta=0.02,
        risk_delta=0.02,
        platform_profile="qr_nfc_fallback",
        amount_multiplier=0.55,
    ),
)


def apply_campaigns(
    scenarios: tuple[Scenario, ...],
    campaigns: tuple[SyntheticCampaign, ...] = DEFAULT_CAMPAIGNS,
) -> dict[str, tuple[Scenario, ...]]:
    return {campaign.name: tuple(campaign.apply(scenario) for scenario in scenarios) for campaign in campaigns}


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
