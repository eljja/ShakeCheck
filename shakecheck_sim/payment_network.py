"""Public payment readiness simulator for ShakeCheck."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass

from .economics import attack_ev, fake_quorum_probability, novelty_score
from .sensor_physics import PhysicalProbe, evaluate_physical_probe


@dataclass(frozen=True)
class PaymentCase:
    name: str
    amount: float
    online: bool
    signed_witnesses: int
    repeat_count: float
    p_bad: float
    collusion: float
    hardware_backed: bool
    active_challenge: bool
    true_distance_m: float
    claimed_distance_m: float
    relay_extra_latency_ms: float
    user_risk: float


@dataclass(frozen=True)
class PaymentDecision:
    case_name: str
    status: str
    amount: float
    instant_limit: float
    effective_witnesses: float
    physical_score: float
    p_fake: float
    attack_ev: float
    reasons: tuple[str, ...]


PAYMENT_CASES: tuple[PaymentCase, ...] = (
    PaymentCase("urban_small_retail", 8.0, True, 4, 0.2, 0.06, 0.05, True, True, 2.0, 2.2, 0.0, 0.08),
    PaymentCase("urban_meal_payment", 32.0, True, 5, 0.4, 0.07, 0.08, True, True, 3.0, 3.2, 0.0, 0.12),
    PaymentCase("rural_low_witness", 12.0, True, 1, 0.1, 0.10, 0.08, True, True, 2.5, 2.8, 0.0, 0.10),
    PaymentCase("high_value_person_to_person", 800.0, True, 4, 0.5, 0.08, 0.10, True, True, 2.0, 2.1, 0.0, 0.35),
    PaymentCase("background_mobile_payment", 16.0, True, 2, 0.3, 0.11, 0.12, True, False, 4.0, 4.5, 0.0, 0.14),
    PaymentCase("relay_attack_attempt", 25.0, True, 3, 0.2, 0.24, 0.20, True, True, 45.0, 2.0, 160.0, 0.25),
    PaymentCase("cluster_farm_payment", 18.0, True, 5, 6.0, 0.22, 0.55, True, True, 2.0, 2.1, 0.0, 0.24),
    PaymentCase("offline_echeck_small", 20.0, False, 3, 0.2, 0.09, 0.08, True, True, 2.5, 2.8, 0.0, 0.18),
    PaymentCase("offline_echeck_high_value", 450.0, False, 5, 0.3, 0.10, 0.10, True, True, 2.0, 2.2, 0.0, 0.40),
    PaymentCase("no_hardware_key", 10.0, True, 3, 0.2, 0.09, 0.08, False, True, 2.0, 2.2, 0.0, 0.16),
)


def decide_payment(case: PaymentCase, *, rng: random.Random) -> PaymentDecision:
    physical = evaluate_physical_probe(
        PhysicalProbe(
            true_distance_m=case.true_distance_m,
            claimed_distance_m=case.claimed_distance_m,
            relay_extra_latency_ms=case.relay_extra_latency_ms,
            sample_count=12,
            active_challenge=case.active_challenge,
        ),
        rng=rng,
    )
    diversity = max(0.10, 1.0 - 0.75 * case.collusion)
    novelty = novelty_score(decayed_repeat_count=case.repeat_count, independence=diversity)
    hardware_factor = 1.0 if case.hardware_backed else 0.62
    challenge_factor = 1.0 if case.active_challenge else 0.72
    effective = case.signed_witnesses * novelty * physical.relay_resistance * hardware_factor * challenge_factor
    p_fake = fake_quorum_probability(p_bad=case.p_bad, effective_witnesses=max(0.1, effective))
    ev = attack_ev(
        amount=case.amount,
        p_success=p_fake,
        setup_cost=18.0 + 6.0 * case.signed_witnesses + 8.0 * case.repeat_count,
        expected_penalty=max(0.0, case.collusion * case.amount * 0.45),
        opportunity_cost=max(0.02, case.amount * 0.003),
    )
    instant_limit = 6.0 + 22.0 * effective * physical.relay_resistance * hardware_factor
    pending_limit = instant_limit * (4.0 if case.online else 2.5)

    reasons: list[str] = []
    if physical.verdict == "PHYSICAL_REJECT":
        reasons.append("physical probe rejected")
    if not case.hardware_backed:
        reasons.append("hardware-backed key missing")
    if ev >= 0:
        reasons.append("attack EV is non-negative")
    if effective < 1.5:
        reasons.append("effective witnesses too low")
    if case.collusion >= 0.35:
        reasons.append("collusion pressure high")

    if (
        case.online
        and case.amount <= instant_limit
        and physical.verdict == "PHYSICAL_OK"
        and ev < 0
        and case.hardware_backed
        and effective >= 1.5
    ):
        status = "INSTANT_ACCEPTED"
    elif case.online and case.amount <= pending_limit and physical.verdict != "PHYSICAL_REJECT" and ev < case.amount * 0.05:
        status = "PENDING_CAPTURE"
        reasons.append("requires delayed settlement or extra witness")
    elif not case.online and case.hardware_backed and physical.verdict != "PHYSICAL_REJECT" and case.amount <= pending_limit:
        status = "ECHECK_PENDING_CLEARING"
        reasons.append("offline e-Check requires later clearing")
    else:
        status = "REJECTED_OR_MANUAL_ESCROW"

    return PaymentDecision(
        case_name=case.name,
        status=status,
        amount=case.amount,
        instant_limit=instant_limit,
        effective_witnesses=effective,
        physical_score=physical.relay_resistance,
        p_fake=p_fake,
        attack_ev=ev,
        reasons=tuple(reasons),
    )


def run_payment_readiness(
    *,
    cases: tuple[PaymentCase, ...] = PAYMENT_CASES,
    runs: int = 100,
    seed: int = 20260523,
) -> list[PaymentDecision]:
    decisions: list[PaymentDecision] = []
    for offset in range(runs):
        rng = random.Random(seed + offset)
        for case in cases:
            decisions.append(decide_payment(case, rng=rng))
    return decisions


def render_payment_readiness_report(*, runs: int = 100, seed: int = 20260523) -> str:
    decisions = run_payment_readiness(runs=runs, seed=seed)
    by_case: dict[str, list[PaymentDecision]] = {}
    for decision in decisions:
        by_case.setdefault(decision.case_name, []).append(decision)

    lines = [
        "# ShakeCheck 공개 결제망 Readiness 시뮬레이션",
        "",
        f"runs per case: `{runs}`",
        f"seed: `{seed}`",
        "",
        "## 1. 케이스별 판정률",
        "",
        "| case | status rates | avg limit | avg m_eff | avg physical | avg P_fake | avg EV_attack |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for name, case_decisions in by_case.items():
        counts = Counter(decision.status for decision in case_decisions)
        rates = ", ".join(f"{status}:{counts[status] / len(case_decisions):.0%}" for status in sorted(counts))
        lines.append(
            f"| {name} | {rates} | "
            f"{_avg(decision.instant_limit for decision in case_decisions):.2f} | "
            f"{_avg(decision.effective_witnesses for decision in case_decisions):.2f} | "
            f"{_avg(decision.physical_score for decision in case_decisions):.2f} | "
            f"{_avg(decision.p_fake for decision in case_decisions):.6f} | "
            f"{_avg(decision.attack_ev for decision in case_decisions):.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. 공개 가능성 판정",
            "",
            "현재 모델 기준 공개 가능한 범위는 `제한된 파일럿`이다. 도심 소액 결제는 즉시 승인 후보가 될 수 있지만, "
            "저밀도 지역, 고액 P2P, background-only, cluster farm, offline high-value는 pending/clearing/manual escrow가 필요하다.",
            "",
            "공개 베타의 최소 조건:",
            "",
            "- instant는 소액, hardware-backed key, active challenge, 충분한 physical score에서만 허용한다.",
            "- offline e-Check는 TEE rollback 방어가 실기기에서 확인되기 전까지 금액 한도를 낮게 둔다.",
            "- high-value는 PC Vault/co-sign/settlement finality 없이는 즉시 승인하지 않는다.",
            "- 모든 공개 payload는 nullifier/commitment 중심이어야 하며 raw 위치, raw RF ID, 사회적 연결을 포함하지 않는다.",
            "",
        ]
    )
    return "\n".join(lines)


def _avg(values: object) -> float:
    items = list(values)
    return sum(items) / max(1, len(items))
