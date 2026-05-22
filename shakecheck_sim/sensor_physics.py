"""Physical-layer sensor model for ShakeCheck feasibility simulations."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class RadioEnvironment:
    tx_power_dbm: float = -59.0
    path_loss_exponent: float = 2.2
    noise_sigma_db: float = 4.0
    challenge_base_ms: float = 18.0
    challenge_jitter_ms: float = 8.0


@dataclass(frozen=True)
class PhysicalProbe:
    true_distance_m: float
    claimed_distance_m: float
    relay_extra_latency_ms: float
    sample_count: int
    active_challenge: bool


@dataclass(frozen=True)
class PhysicalProbeResult:
    mean_rssi_dbm: float
    rssi_std_db: float
    inferred_distance_m: float
    distance_consistency: float
    latency_ms: float
    latency_consistency: float
    relay_resistance: float
    verdict: str


def sample_rssi(distance_m: float, *, env: RadioEnvironment, rng: random.Random) -> float:
    distance = max(0.25, distance_m)
    ideal = env.tx_power_dbm - 10.0 * env.path_loss_exponent * math.log10(distance)
    return ideal + rng.gauss(0.0, env.noise_sigma_db)


def infer_distance(mean_rssi_dbm: float, *, env: RadioEnvironment) -> float:
    exponent = (env.tx_power_dbm - mean_rssi_dbm) / (10.0 * env.path_loss_exponent)
    return max(0.25, 10.0**exponent)


def evaluate_physical_probe(
    probe: PhysicalProbe,
    *,
    env: RadioEnvironment | None = None,
    rng: random.Random | None = None,
) -> PhysicalProbeResult:
    env = env or RadioEnvironment()
    rng = rng or random.Random()
    samples = [sample_rssi(probe.true_distance_m, env=env, rng=rng) for _ in range(max(1, probe.sample_count))]
    mean_rssi = sum(samples) / len(samples)
    variance = sum((sample - mean_rssi) ** 2 for sample in samples) / len(samples)
    rssi_std = math.sqrt(variance)
    inferred = infer_distance(mean_rssi, env=env)

    distance_error = abs(math.log(max(0.25, inferred) / max(0.25, probe.claimed_distance_m)))
    distance_consistency = _clamp(math.exp(-distance_error))

    latency = (
        env.challenge_base_ms
        + probe.true_distance_m * 0.02
        + probe.relay_extra_latency_ms
        + rng.gauss(0.0, env.challenge_jitter_ms)
    )
    expected_latency = env.challenge_base_ms + probe.claimed_distance_m * 0.02
    latency_error = max(0.0, latency - expected_latency)
    latency_consistency = _clamp(math.exp(-latency_error / 45.0))
    active_bonus = 0.18 if probe.active_challenge else -0.12
    stability = _clamp(1.0 - max(0.0, rssi_std - env.noise_sigma_db) / 18.0)
    relay_resistance = _clamp(
        0.40 * distance_consistency
        + 0.30 * latency_consistency
        + 0.18 * stability
        + active_bonus
    )

    if relay_resistance >= 0.78:
        verdict = "PHYSICAL_OK"
    elif relay_resistance >= 0.50:
        verdict = "PHYSICAL_PENDING"
    else:
        verdict = "PHYSICAL_REJECT"

    return PhysicalProbeResult(
        mean_rssi_dbm=mean_rssi,
        rssi_std_db=rssi_std,
        inferred_distance_m=inferred,
        distance_consistency=distance_consistency,
        latency_ms=latency,
        latency_consistency=latency_consistency,
        relay_resistance=relay_resistance,
        verdict=verdict,
    )


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
