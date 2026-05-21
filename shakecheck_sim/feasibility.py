"""Integrated feasibility runs for TEE e-Check, blind treasure, and sensors."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .blind_treasure import (
    TreasureDevice,
    TreasureEncounter,
    create_treasure_epoch,
    evaluate_treasure_encounter,
)
from .offline_echeck import (
    PhysicalEvidence,
    TEEWallet,
    clear_offline_echecks,
    make_conflicting_check,
)
from .sensor_physics import PhysicalProbe, evaluate_physical_probe


@dataclass(frozen=True)
class IntegratedFeasibilitySummary:
    runs: int
    offline_unique_accept_rate: float
    offline_conflict_auto_resolve_rate: float
    offline_conflict_dispute_rate: float
    blind_treasure_match_rate: float
    blind_treasure_false_reveal_rate: float
    sensor_honest_ok_rate: float
    sensor_relay_reject_rate: float


def run_integrated_feasibility(*, runs: int = 300, seed: int = 20260522) -> IntegratedFeasibilitySummary:
    rng = random.Random(seed)
    offline_unique_accepts = 0
    conflict_auto_resolves = 0
    conflict_disputes = 0
    treasure_matches = 0
    false_reveals = 0
    honest_sensor_ok = 0
    relay_sensor_reject = 0

    for index in range(runs):
        wallet = TEEWallet(
            issuer_id=f"issuer-{index}",
            offline_balance=100.0,
            bond=70.0,
            secret=f"issuer-{index}-secret".encode("utf-8"),
            hardware_assurance=rng.uniform(0.75, 0.98),
        )
        honest_evidence = PhysicalEvidence(
            independent_witnesses=rng.randint(2, 6),
            rf_entropy=rng.uniform(0.58, 0.95),
            spatiotemporal_density=rng.uniform(0.58, 0.95),
            hardware_assurance=wallet.hardware_assurance,
            freshness=rng.uniform(0.70, 0.98),
        )
        wallet, check = wallet.issue_echeck(
            receiver_id="honest-receiver",
            amount=rng.uniform(5.0, 45.0),
            issued_at=index,
            evidence=honest_evidence,
        )
        if rng.random() < 0.45:
            if rng.random() < 0.30:
                weak_evidence = PhysicalEvidence(
                    independent_witnesses=max(0, honest_evidence.independent_witnesses - rng.randint(0, 1)),
                    rf_entropy=max(0.0, honest_evidence.rf_entropy - rng.uniform(0.00, 0.08)),
                    spatiotemporal_density=max(0.0, honest_evidence.spatiotemporal_density - rng.uniform(0.00, 0.08)),
                    hardware_assurance=max(0.0, honest_evidence.hardware_assurance - rng.uniform(0.00, 0.12)),
                    freshness=max(0.0, honest_evidence.freshness - rng.uniform(0.00, 0.10)),
                )
            else:
                weak_evidence = PhysicalEvidence(
                    independent_witnesses=rng.randint(0, 2),
                    rf_entropy=rng.uniform(0.15, 0.55),
                    spatiotemporal_density=rng.uniform(0.15, 0.55),
                    hardware_assurance=rng.uniform(0.10, 0.60),
                    freshness=rng.uniform(0.30, 0.80),
                )
            forged = make_conflicting_check(
                check,
                receiver_id="colluding-receiver",
                evidence=weak_evidence,
                attacker_secret=b"rollback",
            )
            decisions = clear_offline_echecks([check, forged], issuer_bonds={wallet.issuer_id: wallet.bond})
            statuses = {decision.status for decision in decisions}
            if "ACCEPTED_CONFLICT_WINNER" in statuses:
                conflict_auto_resolves += 1
            if "DISPUTED" in statuses:
                conflict_disputes += 1
        else:
            decisions = clear_offline_echecks([check], issuer_bonds={wallet.issuer_id: wallet.bond})
            if decisions[0].status == "ACCEPTED":
                offline_unique_accepts += 1

        devices = tuple(
            TreasureDevice(f"device-{i}", f"person-{i}", f"secret-{index}-{i}".encode("utf-8"))
            for i in range(8)
        )
        epoch = create_treasure_epoch(devices, epoch_id=f"epoch-{index}", seed=seed + index)
        hidden = next(device for device in devices if device.device_id == epoch.hidden_treasure_device_id)
        peer = hidden if rng.random() < 0.18 else rng.choice(devices)
        physical_score = rng.uniform(0.45, 0.95)
        match = evaluate_treasure_encounter(
            epoch,
            TreasureEncounter(
                finder_id=f"finder-{index}",
                peer_pseudonym=peer.pseudonym(epoch.epoch_id),
                seconds_after_epoch=rng.randint(20, 2400),
                rank=rng.randint(1, 5),
                physical_score=physical_score,
            ),
        )
        if match.matched:
            treasure_matches += 1
            if peer.device_id != hidden.device_id:
                false_reveals += 1

        honest_probe = evaluate_physical_probe(
            PhysicalProbe(
                true_distance_m=rng.uniform(0.5, 8.0),
                claimed_distance_m=rng.uniform(0.5, 8.0),
                relay_extra_latency_ms=0.0,
                sample_count=12,
                active_challenge=True,
            ),
            rng=rng,
        )
        if honest_probe.verdict == "PHYSICAL_OK":
            honest_sensor_ok += 1

        relay_probe = evaluate_physical_probe(
            PhysicalProbe(
                true_distance_m=rng.uniform(8.0, 80.0),
                claimed_distance_m=rng.uniform(0.5, 12.0),
                relay_extra_latency_ms=rng.uniform(25.0, 260.0),
                sample_count=12,
                active_challenge=True,
            ),
            rng=rng,
        )
        if relay_probe.verdict == "PHYSICAL_REJECT":
            relay_sensor_reject += 1

    conflict_runs = max(1, runs - offline_unique_accepts)
    return IntegratedFeasibilitySummary(
        runs=runs,
        offline_unique_accept_rate=offline_unique_accepts / runs,
        offline_conflict_auto_resolve_rate=conflict_auto_resolves / conflict_runs,
        offline_conflict_dispute_rate=conflict_disputes / conflict_runs,
        blind_treasure_match_rate=treasure_matches / runs,
        blind_treasure_false_reveal_rate=false_reveals / max(1, treasure_matches),
        sensor_honest_ok_rate=honest_sensor_ok / runs,
        sensor_relay_reject_rate=relay_sensor_reject / runs,
    )


def render_integrated_feasibility_report(*, runs: int = 300, seed: int = 20260522) -> str:
    summary = run_integrated_feasibility(runs=runs, seed=seed)
    lines = [
        "# ShakeCheck 통합 가능성 검증 리포트",
        "",
        f"runs: `{runs}`",
        f"seed: `{seed}`",
        "",
        "## 1. 요약 지표",
        "",
        "| 항목 | 값 | 해석 |",
        "|---|---:|---|",
        f"| Offline e-Check unique accept | {summary.offline_unique_accept_rate:.1%} | 충돌 없는 TEE 수표의 정산 성공률 |",
        f"| Offline conflict auto resolve | {summary.offline_conflict_auto_resolve_rate:.1%} | 중복 serial 충돌을 무결성 점수로 자동 판정한 비율 |",
        f"| Offline conflict dispute | {summary.offline_conflict_dispute_rate:.1%} | 자동 판정이 위험해 보류한 비율 |",
        f"| Blind treasure match | {summary.blind_treasure_match_rate:.1%} | 무작위 근접 link에서 보물 match가 난 비율 |",
        f"| Blind treasure false reveal | {summary.blind_treasure_false_reveal_rate:.1%} | commitment 구조상 false reveal은 0이어야 함 |",
        f"| Honest sensor physical ok | {summary.sensor_honest_ok_rate:.1%} | 정상 근접 probe가 즉시 물리 통과한 비율 |",
        f"| Relay sensor reject | {summary.sensor_relay_reject_rate:.1%} | 장거리 relay probe를 거절한 비율 |",
        "",
        "## 2. 개발 판단",
        "",
        "- Offline e-Check는 TEE 없이는 배포 불가다. 그러나 시뮬레이터는 `serial conflict + integrity score + dispute` 경로를 검증하기 시작했다.",
        "- Blind Treasure는 commitment match만으로 끝내면 안 된다. 보상 인정에는 물리 score와 반복 조합 감쇠가 필요하다.",
        "- 센서 모델은 아직 단순하지만 RSSI/latency/active challenge를 분리했으므로 Android 실측 로그로 보정할 수 있다.",
        "- 즉시 범용 결제망은 이 세 검증이 안정화된 뒤에만 실험망으로 올라갈 수 있다.",
        "",
        "## 3. 다음 구현 조건",
        "",
        "```text",
        "TEE rollback safety proven on target devices",
        "sensor false-accept rate measured with real Android/iOS logs",
        "blind treasure reward EV_attack < 0 under multi-device farming",
        "settlement conflict/dispute flow tested under delayed submission",
        "privacy public payload contains no raw device/location/social graph",
        "```",
        "",
    ]
    return "\n".join(lines)
