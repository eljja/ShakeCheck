"""ShakeCheck scenario simulator."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Iterable

from .economics import (
    FeePolicy,
    attack_ev,
    fake_quorum_probability,
    guarantee_limit,
    novelty_score,
    reward_by_rank,
)
from .scenarios import RegionProfile, Scenario
from .synthetic import sample_synthetic_encounter


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    region: str
    expected_ambient_devices: float
    expected_signed_witnesses: float
    sampled_signed_witnesses: int
    effective_witnesses: float
    novelty: float
    context_score: float
    auth_score: float
    threshold: float
    max_limit: float
    p_fake: float
    attack_ev: float
    guarantee_limit: float
    platform_profile: str
    synthetic_observations: int
    synthetic_vendor_buckets: int
    synthetic_rssi_spread: int
    relay_resistance: float
    cluster_confidence: float
    platform_reliability: float
    physical_assurance: float
    decision: str
    notes: tuple[str, ...]


def interaction_area_km2(radius_m: float) -> float:
    radius_km = radius_m / 1000.0
    return math.pi * radius_km * radius_km


def expected_ambient_devices(region: RegionProfile) -> float:
    return (
        region.population_density_km2
        * interaction_area_km2(region.radius_m)
        * region.device_per_person
        * region.broadcast_rate
        * region.online_rate
    )


def expected_signed_witnesses(region: RegionProfile) -> float:
    return (
        region.population_density_km2
        * interaction_area_km2(region.radius_m)
        * region.opt_in_rate
        * region.online_rate
    )


def sample_poisson(lam: float, rng: random.Random) -> int:
    if lam <= 0:
        return 0
    if lam > 40:
        return max(0, int(rng.gauss(lam, math.sqrt(lam))))
    threshold = math.exp(-lam)
    k = 0
    product = 1.0
    while product > threshold:
        k += 1
        product *= rng.random()
    return k - 1


def threshold_for(scenario: Scenario) -> float:
    amount_component = 0.65 * math.log10(max(1.0, scenario.amount + 1.0))
    risk_component = 2.0 * scenario.risk
    return 1.6 + amount_component + risk_component


def max_limit_for(*, effective_witnesses: float, context_score: float, pc_vault: bool, guarantee: float) -> float:
    base = 8.0 * (1.0 + effective_witnesses) * (0.5 + context_score)
    if pc_vault:
        base *= 8.0
    return base + guarantee


def simulate_scenario(scenario: Scenario, *, rng: random.Random, fee_policy: FeePolicy | None = None) -> ScenarioResult:
    fee_policy = fee_policy or FeePolicy()
    ambient = expected_ambient_devices(scenario.region)
    signed_expected = expected_signed_witnesses(scenario.region)
    sampled = sample_poisson(signed_expected, rng)

    diversity_penalty = max(0.15, 1.0 - scenario.collusion * 0.75)
    repeat_penalty = novelty_score(decayed_repeat_count=scenario.repeat_count, independence=diversity_penalty)
    effective = min(sampled, 6) * repeat_penalty
    synthetic = sample_synthetic_encounter(
        scenario,
        rng=rng,
        expected_ambient_devices=ambient,
        sampled_signed_witnesses=sampled,
        novelty=repeat_penalty,
    )
    physical = synthetic.physical_score
    context_score = (
        min(1.0, scenario.region.rf_entropy_bucket / 5.0)
        * scenario.region.location_consistency
        * min(1.0, max(0.1, scenario.region.k_anonymity / 20.0))
    )
    auth_score = effective + context_score + physical

    guarantee = guarantee_limit(
        locked_bond=scenario.guarantor_bond,
        capital=max(scenario.guarantor_bond * 1.2, scenario.guarantor_bond + 1),
        trust=scenario.guarantor_trust,
        remaining_exposure=scenario.guarantor_bond,
        independence=max(0.0, 1.0 - scenario.collusion),
    )
    theta = threshold_for(scenario)
    max_limit = max_limit_for(
        effective_witnesses=effective,
        context_score=context_score,
        pc_vault=scenario.pc_vault,
        guarantee=guarantee,
    ) * (0.70 + 0.30 * physical)
    p_fake = fake_quorum_probability(p_bad=scenario.p_bad, effective_witnesses=max(0.1, effective))
    setup_cost = 20.0 + 5.0 * sampled + 10.0 * scenario.repeat_count
    expected_penalty = scenario.collusion * max(10.0, scenario.amount * 0.5)
    ev = attack_ev(
        amount=max(1.0, scenario.amount * scenario.expected_gain_multiplier),
        p_success=p_fake,
        setup_cost=setup_cost,
        expected_penalty=expected_penalty,
        opportunity_cost=fee_policy.fee(max(1.0, scenario.amount)),
    )

    notes: list[str] = []
    instant_physical_ok = (
        physical >= 0.60
        and synthetic.physical_assurance.relay_resistance >= 0.45
        and synthetic.physical_assurance.cluster_confidence >= 0.50
        and synthetic.physical_assurance.platform_reliability >= 0.50
    )

    if scenario.purpose == "mining":
        if auth_score >= max(1.2, theta * 0.55) and ev < 0:
            decision = "MINING_OK"
        else:
            decision = "MINING_LIMITED"
            notes.append("채굴 보상은 cap 또는 rescue mode 필요")
    elif scenario.purpose == "recovery":
        if scenario.pc_vault and ev < 0:
            decision = "RECOVERY_GUARDED"
            notes.append("복구 지연, recovery quorum, 기존 device 확인 필요")
        else:
            decision = "RECOVERY_REJECT"
            notes.append("복구 증거 부족")
    elif scenario.purpose == "node":
        if scenario.collusion < 0.25 and ev < 0:
            decision = "SERVICE_OK"
        else:
            decision = "SERVICE_LIMITED"
            notes.append("owner/cell cap 없이는 고정 node farming 위험")
    elif auth_score >= theta and scenario.amount <= max_limit and ev < 0 and instant_physical_ok:
        decision = "INSTANT_OK"
    elif scenario.amount <= max_limit * 3.0 and ev < 0:
        decision = "PENDING_OR_GUARDED"
        notes.append("즉시 final 금지, hold/capture/settlement 필요")
    else:
        decision = "REJECT_OR_ESCROW"
        notes.append("현재 증거만으로 승인 불가")

    if scenario.region.k_anonymity < 20:
        notes.append("k-anonymity 부족: coarse bucket 또는 proof 비공개 필요")
    if not instant_physical_ok and scenario.purpose == "payment":
        notes.append("가상 physical assurance 부족: instant 대신 pending/fallback 필요")
    if synthetic.physical_assurance.relay_resistance < 0.45:
        notes.append("가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요")
    if synthetic.physical_assurance.cluster_confidence < 0.50:
        notes.append("가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요")
    if synthetic.physical_assurance.platform_reliability < 0.50:
        notes.append("가상 platform reliability 낮음: background 가정 금지")
    if scenario.collusion >= 0.35:
        notes.append("공모 위험 높음: clique 감쇠/slashing 필요")
    if scenario.pc_vault:
        notes.append("PC Vault 또는 recovery delay 적용")
    if guarantee > 0:
        notes.append(f"보증 한도 {guarantee:.2f} 반영")

    return ScenarioResult(
        name=scenario.name,
        region=scenario.region.name,
        expected_ambient_devices=ambient,
        expected_signed_witnesses=signed_expected,
        sampled_signed_witnesses=sampled,
        effective_witnesses=effective,
        novelty=repeat_penalty,
        context_score=context_score,
        auth_score=auth_score,
        threshold=theta,
        max_limit=max_limit,
        p_fake=p_fake,
        attack_ev=ev,
        guarantee_limit=guarantee,
        platform_profile=synthetic.platform_profile,
        synthetic_observations=synthetic.observation_count,
        synthetic_vendor_buckets=synthetic.distinct_vendor_buckets,
        synthetic_rssi_spread=synthetic.rssi_spread,
        relay_resistance=synthetic.physical_assurance.relay_resistance,
        cluster_confidence=synthetic.physical_assurance.cluster_confidence,
        platform_reliability=synthetic.physical_assurance.platform_reliability,
        physical_assurance=physical,
        decision=decision,
        notes=tuple(notes),
    )


def simulate_many(scenarios: Iterable[Scenario], *, seed: int = 42) -> list[ScenarioResult]:
    rng = random.Random(seed)
    return [simulate_scenario(scenario, rng=rng) for scenario in scenarios]


def long_term_projection(
    *,
    users: int,
    tx_per_user_day: float,
    avg_amount: float,
    fee_policy: FeePolicy,
) -> dict[str, float]:
    annual_tx = users * tx_per_user_day * 365
    annual_volume = annual_tx * avg_amount
    annual_fee = annual_tx * fee_policy.fee(avg_amount)
    return {
        "users": float(users),
        "annual_tx": annual_tx,
        "annual_volume": annual_volume,
        "annual_fee": annual_fee,
        "mobile_mining": annual_fee * fee_policy.mining_share,
        "stationary": annual_fee * fee_policy.stationary_share,
        "burn": annual_fee * fee_policy.burn_share,
        "reserve": annual_fee * fee_policy.reserve_share,
        "security": annual_fee * fee_policy.security_share,
    }


def treasure_curve(*, budget: float = 100.0, winners: int = 20) -> list[tuple[int, float]]:
    return [(rank, reward_by_rank(budget=budget, rank=rank, minutes_after_first=(rank - 1) * 3)) for rank in range(1, winners + 1)]
