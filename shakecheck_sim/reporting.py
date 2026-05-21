"""Markdown report generation for ShakeCheck simulation runs."""

from __future__ import annotations

from .economics import FeePolicy
from .simulator import ScenarioResult, long_term_projection, treasure_curve


def bar(value: float, *, scale: float, width: int = 20) -> str:
    filled = max(0, min(width, int(round(value / scale * width))))
    return "#" * filled + "." * (width - filled)


def decision_ko(decision: str) -> str:
    return {
        "INSTANT_OK": "즉시 승인 가능",
        "PENDING_OR_GUARDED": "보류/보호 승인",
        "REJECT_OR_ESCROW": "거절 또는 별도 escrow",
        "MINING_OK": "채굴 가능",
        "MINING_LIMITED": "제한 채굴",
        "RECOVERY_GUARDED": "보호 복구",
        "RECOVERY_REJECT": "복구 거절",
        "SERVICE_OK": "서비스 node 가능",
        "SERVICE_LIMITED": "서비스 node 제한",
    }.get(decision, decision)


def render_report(results: list[ScenarioResult], *, seed: int) -> str:
    fee_policy = FeePolicy()
    lines: list[str] = []
    lines.append("# ShakeCheck 시뮬레이터 검증 보고서")
    lines.append("")
    lines.append(f"seed: `{seed}`")
    lines.append("")
    lines.append("## 1. 판정 요약")
    lines.append("")
    lines.append("| 시나리오 | 지역 | 판정 | auth/threshold | effective witness | physical | P_fake | EV_attack |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|")
    for result in results:
        lines.append(
            f"| {result.name} | {result.region} | {decision_ko(result.decision)} | "
            f"{result.auth_score:.2f}/{result.threshold:.2f} | {result.effective_witnesses:.2f} | "
            f"{result.physical_assurance:.2f} | {result.p_fake:.6f} | {result.attack_ev:.2f} |"
        )

    lines.append("")
    lines.append("## 2. 시나리오별 그래프")
    lines.append("")
    for result in results:
        lines.append(f"### {result.name}")
        lines.append("")
        lines.append(f"- 지역: {result.region}")
        lines.append(f"- 판정: `{decision_ko(result.decision)}`")
        lines.append(f"- ambient 예상 장비: `{result.expected_ambient_devices:.2f}`")
        lines.append(f"- signed witness 기대값/샘플: `{result.expected_signed_witnesses:.2f}` / `{result.sampled_signed_witnesses}`")
        lines.append(f"- 신규성/공모 감쇠: `{result.novelty:.3f}`")
        lines.append(f"- synthetic platform: `{result.platform_profile}`")
        lines.append(
            f"- synthetic RF 관측: `{result.synthetic_observations}` obs, "
            f"`{result.synthetic_vendor_buckets}` vendor buckets, RSSI spread `{result.synthetic_rssi_spread}`"
        )
        lines.append(
            f"- physical assurance: relay `{result.relay_resistance:.2f}`, "
            f"cluster `{result.cluster_confidence:.2f}`, platform `{result.platform_reliability:.2f}`, "
            f"score `{result.physical_assurance:.2f}`"
        )
        lines.append(f"- 한도: `{result.max_limit:.2f} V`")
        lines.append("")
        lines.append("```text")
        lines.append(f"Auth      [{bar(result.auth_score, scale=max(result.threshold, 1.0))}] {result.auth_score:.2f}")
        lines.append(f"Threshold [{bar(result.threshold, scale=max(result.threshold, 1.0))}] {result.threshold:.2f}")
        lines.append(f"Witness   [{bar(result.effective_witnesses, scale=6.0)}] {result.effective_witnesses:.2f}")
        lines.append(f"Context   [{bar(result.context_score, scale=1.0)}] {result.context_score:.2f}")
        lines.append(f"Physical  [{bar(result.physical_assurance, scale=1.0)}] {result.physical_assurance:.2f}")
        lines.append("```")
        if result.notes:
            lines.append("")
            for note in result.notes:
                lines.append(f"- {note}")
        lines.append("")

    lines.append("## 3. 시스템 장기 유지 경제 예시")
    lines.append("")
    lines.append("가정: 평균 결제액 15 V, 사용자당 일 1.5회 거래, 수수료 0.3% + 0.01 V.")
    lines.append("")
    lines.append("| 사용자 | 연간 거래 수 | 연간 거래액 | 수수료 pool | 이동 채굴 | 고정 node | burn |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|")
    for users in (10_000, 100_000, 1_000_000, 10_000_000, 100_000_000):
        p = long_term_projection(users=users, tx_per_user_day=1.5, avg_amount=15.0, fee_policy=fee_policy)
        lines.append(
            f"| {users:,} | {p['annual_tx']:,.0f} | {p['annual_volume']:,.0f} V | "
            f"{p['annual_fee']:,.0f} V | {p['mobile_mining']:,.0f} V | "
            f"{p['stationary']:,.0f} V | {p['burn']:,.0f} V |"
        )

    lines.append("")
    lines.append("## 4. 보물찾기 보상 곡선")
    lines.append("")
    lines.append("budget 100 V, rank penalty와 time decay를 동시에 적용한 예시.")
    lines.append("")
    lines.append("| rank | reward | graph |")
    lines.append("|---:|---:|---|")
    for rank, reward in treasure_curve(budget=100.0, winners=12):
        lines.append(f"| {rank} | {reward:.2f} V | `{bar(reward, scale=100.0)}` |")

    lines.append("")
    lines.append("## 5. 결론")
    lines.append("")
    instant = sum(1 for r in results if r.decision == "INSTANT_OK")
    pending = sum(1 for r in results if r.decision == "PENDING_OR_GUARDED")
    mining = sum(1 for r in results if r.decision in {"MINING_OK", "MINING_LIMITED"})
    recovery = sum(1 for r in results if r.decision in {"RECOVERY_GUARDED", "RECOVERY_REJECT"})
    service = sum(1 for r in results if r.decision in {"SERVICE_OK", "SERVICE_LIMITED"})
    rejected = sum(1 for r in results if r.decision == "REJECT_OR_ESCROW")
    lines.append(f"- 즉시 승인: `{instant}`개")
    lines.append(f"- 보류/보호 승인: `{pending}`개")
    lines.append(f"- 채굴 계열: `{mining}`개")
    lines.append(f"- 복구 계열: `{recovery}`개")
    lines.append(f"- 고정 node 계열: `{service}`개")
    lines.append(f"- 거절/별도 escrow: `{rejected}`개")
    lines.append("")
    lines.append("시뮬레이션상 ShakeCheck는 단일 모드 결제망이 아니라 adaptive check layer로 구현해야 한다. 도심 소액은 즉시성이 가능하지만, 저밀도·고액·공모 위험 거래는 pending, PC Vault, 보증 bond, settlement finality가 필요하다.")
    lines.append("")
    return "\n".join(lines)
