"""Calibration sweeps for ShakeCheck simulator parameters."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .economics import fake_quorum_probability
from .scenarios import REGIONS, RegionProfile
from .simulator import expected_signed_witnesses
from .synthetic import PLATFORM_PROFILES


@dataclass(frozen=True)
class QuorumSweepRow:
    p_bad: float
    effective_witnesses: float
    p_fake: float


@dataclass(frozen=True)
class RegionWitnessRow:
    region: str
    expected_signed_witnesses: float
    recommended_mode: str


@dataclass(frozen=True)
class PlatformPriorRow:
    profile: str
    scan_reliability: float
    active_challenge_rate: float
    hardware_key_rate: float
    recommended_use: str


def quorum_sweep(
    *,
    p_bad_values: tuple[float, ...] = (0.03, 0.05, 0.10, 0.20, 0.35),
    witness_values: tuple[float, ...] = (1, 2, 3, 4, 5, 6),
) -> list[QuorumSweepRow]:
    rows: list[QuorumSweepRow] = []
    for p_bad in p_bad_values:
        for witnesses in witness_values:
            rows.append(
                QuorumSweepRow(
                    p_bad=p_bad,
                    effective_witnesses=float(witnesses),
                    p_fake=fake_quorum_probability(p_bad=p_bad, effective_witnesses=float(witnesses)),
                )
            )
    return rows


def minimum_witnesses_for_target(*, p_bad: float, target_p_fake: float) -> int:
    if not 0 < p_bad < 1:
        raise ValueError("p_bad must be between 0 and 1")
    if not 0 < target_p_fake < 1:
        raise ValueError("target_p_fake must be between 0 and 1")
    return max(1, math.ceil(math.log(target_p_fake) / math.log(p_bad)))


def classify_region(region: RegionProfile) -> RegionWitnessRow:
    expected = expected_signed_witnesses(region)
    if expected >= 3.0:
        mode = "instant_candidate"
    elif expected >= 1.0:
        mode = "assisted_or_pending"
    else:
        mode = "pending_or_anchor_required"
    return RegionWitnessRow(
        region=region.name,
        expected_signed_witnesses=expected,
        recommended_mode=mode,
    )


def region_witness_sweep() -> list[RegionWitnessRow]:
    return [classify_region(region) for region in REGIONS.values()]


def platform_prior_sweep() -> list[PlatformPriorRow]:
    rows: list[PlatformPriorRow] = []
    for profile in PLATFORM_PROFILES.values():
        if profile.scan_reliability >= 0.70 and profile.active_challenge_rate >= 0.70:
            mode = "instant_candidate"
        elif profile.scan_reliability >= 0.45:
            mode = "pending_or_fallback"
        else:
            mode = "background_only_not_instant"
        rows.append(
            PlatformPriorRow(
                profile=profile.name,
                scan_reliability=profile.scan_reliability,
                active_challenge_rate=profile.active_challenge_rate,
                hardware_key_rate=profile.hardware_key_rate,
                recommended_use=mode,
            )
        )
    return rows


def render_calibration_report() -> str:
    lines: list[str] = []
    lines.append("# ShakeCheck Calibration 리포트")
    lines.append("")
    lines.append("## 1. 가짜 quorum 민감도")
    lines.append("")
    lines.append("| p_bad | m_eff | P_fake |")
    lines.append("|---:|---:|---:|")
    for row in quorum_sweep():
        lines.append(f"| {row.p_bad:.2f} | {row.effective_witnesses:.0f} | {row.p_fake:.8f} |")

    lines.append("")
    lines.append("## 2. 최소 유효 witness 수")
    lines.append("")
    lines.append("Target: `P_fake <= 0.0001`")
    lines.append("")
    lines.append("| p_bad | minimum m_eff |")
    lines.append("|---:|---:|")
    for p_bad in (0.03, 0.05, 0.10, 0.20, 0.35):
        lines.append(f"| {p_bad:.2f} | {minimum_witnesses_for_target(p_bad=p_bad, target_p_fake=0.0001)} |")

    lines.append("")
    lines.append("## 3. 지역별 witness 가능성")
    lines.append("")
    lines.append("| 지역 | signed witness 기대값 | 권장 모드 |")
    lines.append("|---|---:|---|")
    for row in region_witness_sweep():
        lines.append(f"| {row.region} | {row.expected_signed_witnesses:.2f} | {row.recommended_mode} |")

    lines.append("")
    lines.append("## 4. Synthetic platform prior")
    lines.append("")
    lines.append("실측 로그가 아니라 공식 OS 제약과 제품 가정을 반영한 가상 prior다.")
    lines.append("")
    lines.append("| profile | scan reliability | active challenge | hardware key | 권장 사용 |")
    lines.append("|---|---:|---:|---:|---|")
    for row in platform_prior_sweep():
        lines.append(
            f"| {row.profile} | {row.scan_reliability:.2f} | {row.active_challenge_rate:.2f} | "
            f"{row.hardware_key_rate:.2f} | {row.recommended_use} |"
        )

    lines.append("")
    lines.append("## 5. 해석")
    lines.append("")
    lines.append("- `m_eff=3`은 지역의 bad/colluding 확률이 매우 낮을 때만 충분하다.")
    lines.append("- 고밀도 지역은 즉시 check를 시도할 수 있지만, 저밀도 지역은 pending, anchor, vault-assisted flow가 필요하다.")
    lines.append("- 이 시뮬레이터의 목표는 실측 보정이 아니라 synthetic prior로 실제 구동 경로를 끝까지 검증하는 것이다.")
    lines.append("")
    return "\n".join(lines)
