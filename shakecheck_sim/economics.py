"""Economic and risk formulas for ShakeCheck simulations."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FeePolicy:
    fixed_fee: float = 0.01
    rate: float = 0.003
    mining_share: float = 0.40
    stationary_share: float = 0.20
    burn_share: float = 0.25
    reserve_share: float = 0.10
    security_share: float = 0.05

    def fee(self, amount: float) -> float:
        return max(self.fixed_fee, self.fixed_fee + amount * self.rate)


def novelty_score(*, decayed_repeat_count: float, alpha: float = 0.42, independence: float = 1.0) -> float:
    return math.exp(-alpha * max(0.0, decayed_repeat_count)) * max(0.0, min(1.0, independence))


def fake_quorum_probability(*, p_bad: float, effective_witnesses: float) -> float:
    p = max(0.0, min(1.0, p_bad))
    return p**max(0.0, effective_witnesses)


def attack_ev(
    *,
    amount: float,
    p_success: float,
    setup_cost: float,
    expected_penalty: float,
    opportunity_cost: float = 0.0,
) -> float:
    return amount * p_success - setup_cost - expected_penalty - opportunity_cost


def guarantee_limit(
    *,
    locked_bond: float,
    capital: float,
    trust: float,
    remaining_exposure: float,
    independence: float,
    alpha: float = 0.75,
    beta: float = 0.35,
    gamma: float = 1.0,
    delta: float = 0.40,
) -> float:
    trust = max(0.0, min(1.0, trust))
    independence = max(0.0, min(1.0, independence))
    return min(
        alpha * locked_bond,
        beta * capital * trust,
        gamma * remaining_exposure,
        delta * independence * capital,
    )


def reward_by_rank(
    *,
    budget: float,
    rank: int,
    minutes_after_first: float,
    lambda_rank: float = 0.35,
    half_life_minutes: float = 30.0,
) -> float:
    if rank < 1:
        raise ValueError("rank must be >= 1")
    lambda_time = math.log(2) / half_life_minutes
    raw = math.exp(-lambda_rank * (rank - 1)) * math.exp(-lambda_time * max(0.0, minutes_after_first))
    return budget * raw


def adaptive_fee_rate(
    *,
    target_fee_pool: float,
    annual_volume: float,
    fixed_fee: float,
    average_amount: float,
    minimum: float = 0.0002,
    maximum: float = 0.003,
) -> float:
    if annual_volume <= 0 or average_amount <= 0:
        return maximum
    rate = (target_fee_pool / annual_volume) - (fixed_fee / average_amount)
    return max(minimum, min(maximum, rate))

