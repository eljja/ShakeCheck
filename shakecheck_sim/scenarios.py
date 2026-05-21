"""Predefined ShakeCheck validation scenarios."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RegionProfile:
    name: str
    population_density_km2: float
    device_per_person: float
    broadcast_rate: float
    opt_in_rate: float
    online_rate: float
    radius_m: float
    k_anonymity: int
    location_consistency: float
    rf_entropy_bucket: int


@dataclass(frozen=True)
class Scenario:
    name: str
    region: RegionProfile
    amount: float
    risk: float
    p_bad: float
    collusion: float
    repeat_count: float
    purpose: str = "payment"
    guarantor_bond: float = 0.0
    guarantor_trust: float = 0.0
    pc_vault: bool = False
    expected_gain_multiplier: float = 1.0
    platform_profile: str | None = None


REGIONS: dict[str, RegionProfile] = {
    "global_average": RegionProfile(
        name="세계 평균",
        population_density_km2=62,
        device_per_person=2.2,
        broadcast_rate=0.55,
        opt_in_rate=0.08,
        online_rate=0.65,
        radius_m=35,
        k_anonymity=14,
        location_consistency=0.70,
        rf_entropy_bucket=2,
    ),
    "seoul_dense": RegionProfile(
        name="서울 고밀도 도심",
        population_density_km2=16_000,
        device_per_person=3.2,
        broadcast_rate=0.75,
        opt_in_rate=0.18,
        online_rate=0.82,
        radius_m=35,
        k_anonymity=90,
        location_consistency=0.88,
        rf_entropy_bucket=5,
    ),
    "manhattan_peak": RegionProfile(
        name="초고밀도 상업지",
        population_density_km2=28_000,
        device_per_person=3.4,
        broadcast_rate=0.78,
        opt_in_rate=0.16,
        online_rate=0.85,
        radius_m=30,
        k_anonymity=150,
        location_consistency=0.84,
        rf_entropy_bucket=5,
    ),
    "rural_korea": RegionProfile(
        name="농어촌 상점",
        population_density_km2=45,
        device_per_person=2.0,
        broadcast_rate=0.45,
        opt_in_rate=0.05,
        online_rate=0.58,
        radius_m=60,
        k_anonymity=8,
        location_consistency=0.62,
        rf_entropy_bucket=1,
    ),
    "us_midwest": RegionProfile(
        name="미국 중부 저밀도",
        population_density_km2=9,
        device_per_person=2.4,
        broadcast_rate=0.50,
        opt_in_rate=0.04,
        online_rate=0.62,
        radius_m=80,
        k_anonymity=5,
        location_consistency=0.60,
        rf_entropy_bucket=1,
    ),
    "mall_anchor": RegionProfile(
        name="쇼핑몰/상점 anchor",
        population_density_km2=8_000,
        device_per_person=3.0,
        broadcast_rate=0.72,
        opt_in_rate=0.14,
        online_rate=0.80,
        radius_m=45,
        k_anonymity=70,
        location_consistency=0.90,
        rf_entropy_bucket=5,
    ),
}


SCENARIOS: tuple[Scenario, ...] = (
    Scenario("도심 편의점 소액 결제", REGIONS["seoul_dense"], 4.5, 0.15, 0.03, 0.02, 0.2, platform_profile="android_foreground"),
    Scenario("지하철역 커피 결제", REGIONS["manhattan_peak"], 6.0, 0.18, 0.04, 0.02, 0.3, platform_profile="ios_foreground"),
    Scenario("서울 골목 심야 P2P", REGIONS["seoul_dense"], 35.0, 0.35, 0.08, 0.08, 1.2),
    Scenario("농어촌 상점 결제", REGIONS["rural_korea"], 12.0, 0.28, 0.07, 0.06, 0.7, platform_profile="android_background"),
    Scenario("미국 중부 개인 간 거래", REGIONS["us_midwest"], 25.0, 0.45, 0.10, 0.08, 0.9, platform_profile="ios_background"),
    Scenario("고액 중고차 거래", REGIONS["mall_anchor"], 8_000.0, 0.80, 0.08, 0.12, 0.5, guarantor_bond=12_000, guarantor_trust=0.70, pc_vault=True, platform_profile="qr_nfc_fallback"),
    Scenario("주택 계약금", REGIONS["seoul_dense"], 50_000.0, 0.95, 0.06, 0.10, 0.5, guarantor_bond=70_000, guarantor_trust=0.75, pc_vault=True, platform_profile="qr_nfc_fallback"),
    Scenario("모바일 도난 후 송금", REGIONS["seoul_dense"], 700.0, 0.90, 0.15, 0.12, 0.2, pc_vault=False, platform_profile="android_background"),
    Scenario("피싱 서명 유도", REGIONS["global_average"], 400.0, 0.85, 0.12, 0.10, 0.2, pc_vault=False, platform_profile="ios_background"),
    Scenario("보증자와 수신자 공모", REGIONS["seoul_dense"], 2_000.0, 0.75, 0.12, 0.50, 2.0, guarantor_bond=1_000, guarantor_trust=0.35),
    Scenario("반복 clique 채굴 농장", REGIONS["seoul_dense"], 0.0, 0.25, 0.20, 0.70, 8.0, purpose="mining"),
    Scenario("보물찾기 챌린지 1등", REGIONS["mall_anchor"], 0.0, 0.10, 0.03, 0.02, 0.1, purpose="mining"),
    Scenario("대형 고정 인프라 내부 거래", REGIONS["mall_anchor"], 1_500.0, 0.65, 0.10, 0.35, 3.0, platform_profile="stationary_node"),
    Scenario("고정 PC node Sybil farming", REGIONS["global_average"], 0.0, 0.50, 0.18, 0.40, 5.0, purpose="node", platform_profile="stationary_node"),
    Scenario("저밀도 Witness Rescue 채굴", REGIONS["us_midwest"], 0.0, 0.20, 0.07, 0.04, 0.1, purpose="mining"),
    Scenario("PC Vault 분실 복구", REGIONS["global_average"], 0.0, 0.55, 0.06, 0.05, 0.2, purpose="recovery", pc_vault=True, platform_profile="qr_nfc_fallback"),
)
