"""Privacy-safe context summarization.

Platform apps may collect raw sensor observations locally, but they must convert
them to LocalContextSummary before creating receipts or decisions.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .models import LocalContextSummary, ObservationMode, PhysicalAssurance


FORBIDDEN_PUBLIC_KEYS = {
    "raw_latitude",
    "raw_longitude",
    "gps_trace",
    "wifi_bssid",
    "wifi_ssid",
    "ble_mac",
    "ble_advertising_id",
    "device_serial",
    "imei",
    "social_edge",
    "behavior_trace",
    "accelerometer_trace",
    "gyro_trace",
    "magnetometer_trace",
}


@dataclass(frozen=True)
class RawObservation:
    """Local-only raw observation used by platform adapters.

    This class is allowed inside device memory, tests, and mocks. Its fields
    must never be serialized into proof envelopes.
    """

    latitude: float
    longitude: float
    timestamp_seconds: int
    rf_observation_count: int
    distinct_vendor_count: int
    signal_entropy: float
    location_consistency: float
    nearby_population_hint: int
    relay_resistance_hint: float = 0.0
    cluster_confidence_hint: float = 0.0
    platform_reliability_hint: float = 0.0
    hardware_backed_key: bool = False
    active_challenge: bool = False
    observation_mode: ObservationMode = ObservationMode.FOREGROUND_ACTIVE

    def validate(self) -> None:
        if not -90.0 <= self.latitude <= 90.0:
            raise ValueError("latitude out of range")
        if not -180.0 <= self.longitude <= 180.0:
            raise ValueError("longitude out of range")
        if self.timestamp_seconds < 0:
            raise ValueError("timestamp_seconds must be non-negative")
        if self.rf_observation_count < 0:
            raise ValueError("rf_observation_count must be non-negative")
        if self.distinct_vendor_count < 0:
            raise ValueError("distinct_vendor_count must be non-negative")
        if not 0.0 <= self.signal_entropy <= 1.0:
            raise ValueError("signal_entropy must be between 0 and 1")
        if not 0.0 <= self.location_consistency <= 1.0:
            raise ValueError("location_consistency must be between 0 and 1")
        if self.nearby_population_hint < 0:
            raise ValueError("nearby_population_hint must be non-negative")
        PhysicalAssurance(
            relay_resistance=self.relay_resistance_hint,
            cluster_confidence=self.cluster_confidence_hint,
            platform_reliability=self.platform_reliability_hint,
            hardware_backed_key=self.hardware_backed_key,
            active_challenge=self.active_challenge,
            observation_mode=self.observation_mode,
        ).validate()


@dataclass(frozen=True)
class ContextPolicy:
    cell_precision_degrees: float = 0.01
    time_bucket_seconds: int = 900
    min_k_anonymity: int = 20
    max_rf_bucket: int = 5

    def validate(self) -> None:
        if self.cell_precision_degrees <= 0:
            raise ValueError("cell_precision_degrees must be positive")
        if self.time_bucket_seconds <= 0:
            raise ValueError("time_bucket_seconds must be positive")
        if self.min_k_anonymity <= 0:
            raise ValueError("min_k_anonymity must be positive")
        if self.max_rf_bucket <= 0:
            raise ValueError("max_rf_bucket must be positive")


def summarize_observation(observation: RawObservation, *, policy: ContextPolicy | None = None) -> LocalContextSummary:
    policy = policy or ContextPolicy()
    observation.validate()
    policy.validate()
    coarse_lat = _bucket_float(observation.latitude, policy.cell_precision_degrees)
    coarse_lon = _bucket_float(observation.longitude, policy.cell_precision_degrees)
    coarse_cell = f"cell:{coarse_lat:.2f}:{coarse_lon:.2f}"
    time_bucket = f"t:{observation.timestamp_seconds // policy.time_bucket_seconds}"
    entropy_score = (
        0.60 * observation.signal_entropy
        + 0.25 * min(1.0, observation.rf_observation_count / 50.0)
        + 0.15 * min(1.0, observation.distinct_vendor_count / 10.0)
    )
    rf_entropy_bucket = max(0, min(policy.max_rf_bucket, math.ceil(entropy_score * policy.max_rf_bucket)))
    return LocalContextSummary(
        coarse_cell=coarse_cell,
        time_bucket=time_bucket,
        rf_entropy_bucket=rf_entropy_bucket,
        location_consistency=observation.location_consistency,
        k_anonymity=observation.nearby_population_hint,
        physical_assurance=PhysicalAssurance(
            relay_resistance=observation.relay_resistance_hint,
            cluster_confidence=observation.cluster_confidence_hint,
            platform_reliability=observation.platform_reliability_hint,
            hardware_backed_key=observation.hardware_backed_key,
            active_challenge=observation.active_challenge,
            observation_mode=observation.observation_mode,
        ),
    )


def assert_public_context_safe(payload: dict[str, object]) -> None:
    for key, value in payload.items():
        lowered_key = key.lower()
        if lowered_key in FORBIDDEN_PUBLIC_KEYS:
            raise ValueError(f"forbidden public key: {key}")
        if isinstance(value, str):
            lowered_value = value.lower()
            for marker in FORBIDDEN_PUBLIC_KEYS:
                if marker in lowered_value:
                    raise ValueError(f"forbidden public value in {key}")


def _bucket_float(value: float, precision: float) -> float:
    return math.floor(value / precision) * precision
