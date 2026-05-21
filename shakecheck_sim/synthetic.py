"""Synthetic observation model for ShakeCheck simulations.

The simulator intentionally does not depend on real device logs. These profiles
act as conservative priors for foreground/background BLE, QR/NFC fallback, and
stationary nodes so end-to-end protocol behavior can be exercised virtually.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from shakecheck_sdk import ObservationMode, PhysicalAssurance

from .scenarios import RegionProfile, Scenario


@dataclass(frozen=True)
class SyntheticPlatformProfile:
    name: str
    observation_mode: ObservationMode
    foreground_factor: float
    scan_reliability: float
    active_challenge_rate: float
    hardware_key_rate: float
    relay_prior: float
    cluster_noise: float


@dataclass(frozen=True)
class SyntheticEncounter:
    platform_profile: str
    observation_count: int
    distinct_vendor_buckets: int
    rssi_spread: int
    active_challenge: bool
    hardware_backed_key: bool
    physical_assurance: PhysicalAssurance

    @property
    def physical_score(self) -> float:
        return self.physical_assurance.score()


PLATFORM_PROFILES: dict[str, SyntheticPlatformProfile] = {
    "android_foreground": SyntheticPlatformProfile(
        name="android_foreground",
        observation_mode=ObservationMode.FOREGROUND_ACTIVE,
        foreground_factor=1.00,
        scan_reliability=0.78,
        active_challenge_rate=0.82,
        hardware_key_rate=0.74,
        relay_prior=0.18,
        cluster_noise=0.18,
    ),
    "android_background": SyntheticPlatformProfile(
        name="android_background",
        observation_mode=ObservationMode.BACKGROUND_PASSIVE,
        foreground_factor=0.46,
        scan_reliability=0.48,
        active_challenge_rate=0.36,
        hardware_key_rate=0.74,
        relay_prior=0.26,
        cluster_noise=0.26,
    ),
    "ios_foreground": SyntheticPlatformProfile(
        name="ios_foreground",
        observation_mode=ObservationMode.FOREGROUND_ACTIVE,
        foreground_factor=0.86,
        scan_reliability=0.70,
        active_challenge_rate=0.74,
        hardware_key_rate=0.82,
        relay_prior=0.20,
        cluster_noise=0.22,
    ),
    "ios_background": SyntheticPlatformProfile(
        name="ios_background",
        observation_mode=ObservationMode.BACKGROUND_PASSIVE,
        foreground_factor=0.30,
        scan_reliability=0.30,
        active_challenge_rate=0.24,
        hardware_key_rate=0.82,
        relay_prior=0.30,
        cluster_noise=0.32,
    ),
    "qr_nfc_fallback": SyntheticPlatformProfile(
        name="qr_nfc_fallback",
        observation_mode=ObservationMode.QR_NFC_FALLBACK,
        foreground_factor=0.62,
        scan_reliability=0.74,
        active_challenge_rate=0.92,
        hardware_key_rate=0.70,
        relay_prior=0.12,
        cluster_noise=0.24,
    ),
    "stationary_node": SyntheticPlatformProfile(
        name="stationary_node",
        observation_mode=ObservationMode.STATIONARY_NODE,
        foreground_factor=1.18,
        scan_reliability=0.88,
        active_challenge_rate=0.86,
        hardware_key_rate=0.90,
        relay_prior=0.10,
        cluster_noise=0.12,
    ),
}


def profile_for_scenario(scenario: Scenario) -> SyntheticPlatformProfile:
    if scenario.platform_profile:
        return PLATFORM_PROFILES[scenario.platform_profile]
    if scenario.purpose == "node":
        return PLATFORM_PROFILES["stationary_node"]
    if scenario.purpose == "recovery":
        return PLATFORM_PROFILES["qr_nfc_fallback"]
    return PLATFORM_PROFILES["android_foreground"]


def sample_synthetic_encounter(
    scenario: Scenario,
    *,
    rng: random.Random,
    expected_ambient_devices: float,
    sampled_signed_witnesses: int,
    novelty: float,
) -> SyntheticEncounter:
    profile = profile_for_scenario(scenario)
    observed_mean = expected_ambient_devices * profile.foreground_factor * profile.scan_reliability
    observation_count = max(0, int(rng.gauss(observed_mean, max(1.0, observed_mean**0.5))))
    distinct_vendor_buckets = max(
        0,
        min(
            12,
            int(round((observation_count**0.5) * (0.9 + rng.random() * 0.4))),
        ),
    )
    density_factor = min(1.0, expected_ambient_devices / 20.0)
    rssi_spread = max(0, min(70, int(rng.gauss(16 + 38 * density_factor, 8))))
    active_challenge = rng.random() < profile.active_challenge_rate
    hardware_backed_key = rng.random() < profile.hardware_key_rate

    relay_pressure = min(1.0, profile.relay_prior + scenario.p_bad * 0.45 + scenario.collusion * 0.35)
    cluster_pressure = min(1.0, profile.cluster_noise + scenario.collusion * 0.55 + scenario.repeat_count * 0.03)
    witness_factor = min(1.0, sampled_signed_witnesses / 4.0)
    vendor_factor = min(1.0, distinct_vendor_buckets / 8.0)
    spread_factor = min(1.0, rssi_spread / 60.0)

    relay_resistance = _clamp(
        0.30 * spread_factor
        + 0.25 * witness_factor
        + 0.25 * profile.scan_reliability
        + (0.20 if active_challenge else 0.0)
        - 0.42 * relay_pressure
        + rng.uniform(-0.06, 0.06)
    )
    cluster_confidence = _clamp(
        0.36 * vendor_factor
        + 0.28 * witness_factor
        + 0.24 * novelty
        + 0.12 * (1.0 - scenario.collusion)
        - 0.35 * cluster_pressure
        + rng.uniform(-0.05, 0.05)
    )
    platform_reliability = _clamp(
        0.62 * profile.scan_reliability
        + 0.18 * scenario.region.online_rate
        + 0.10 * min(1.0, scenario.region.broadcast_rate)
        + (0.10 if profile.observation_mode != ObservationMode.BACKGROUND_PASSIVE else -0.08)
        + rng.uniform(-0.04, 0.04)
    )

    return SyntheticEncounter(
        platform_profile=profile.name,
        observation_count=observation_count,
        distinct_vendor_buckets=distinct_vendor_buckets,
        rssi_spread=rssi_spread,
        active_challenge=active_challenge,
        hardware_backed_key=hardware_backed_key,
        physical_assurance=PhysicalAssurance(
            relay_resistance=relay_resistance,
            cluster_confidence=cluster_confidence,
            platform_reliability=platform_reliability,
            hardware_backed_key=hardware_backed_key,
            active_challenge=active_challenge,
            observation_mode=profile.observation_mode,
        ),
    )


def synthetic_region_mode(region: RegionProfile) -> str:
    if region.k_anonymity >= 50 and expected_virtual_witnesses(region) >= 3.0:
        return "instant_candidate"
    if region.k_anonymity >= 15:
        return "assisted_or_pending"
    return "pending_or_anchor_required"


def expected_virtual_witnesses(region: RegionProfile) -> float:
    return region.population_density_km2 * 3.14159 * (region.radius_m / 1000.0) ** 2 * region.opt_in_rate


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
