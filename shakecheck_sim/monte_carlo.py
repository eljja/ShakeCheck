"""Monte Carlo runner for scenario robustness checks."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .scenarios import SCENARIOS, Scenario
from .simulator import ScenarioResult, simulate_many


@dataclass(frozen=True)
class MonteCarloScenarioSummary:
    name: str
    runs: int
    decision_rates: dict[str, float]
    avg_auth_margin: float
    avg_effective_witnesses: float
    avg_physical_assurance: float
    avg_attack_ev: float


def _summarize(results: list[ScenarioResult]) -> MonteCarloScenarioSummary:
    decisions = Counter(result.decision for result in results)
    runs = len(results)
    return MonteCarloScenarioSummary(
        name=results[0].name,
        runs=runs,
        decision_rates={decision: count / runs for decision, count in sorted(decisions.items())},
        avg_auth_margin=sum(result.auth_score - result.threshold for result in results) / runs,
        avg_effective_witnesses=sum(result.effective_witnesses for result in results) / runs,
        avg_physical_assurance=sum(result.physical_assurance for result in results) / runs,
        avg_attack_ev=sum(result.attack_ev for result in results) / runs,
    )


def run_monte_carlo(
    *,
    scenarios: tuple[Scenario, ...] = SCENARIOS,
    runs: int = 200,
    seed: int = 1_000,
) -> list[MonteCarloScenarioSummary]:
    buckets: dict[str, list[ScenarioResult]] = {scenario.name: [] for scenario in scenarios}
    for offset in range(runs):
        results = simulate_many(scenarios, seed=seed + offset)
        for result in results:
            buckets[result.name].append(result)
    return [_summarize(results) for results in buckets.values()]


def render_monte_carlo_report(*, runs: int = 200, seed: int = 1_000) -> str:
    summaries = run_monte_carlo(runs=runs, seed=seed)
    lines: list[str] = []
    lines.append("# ShakeCheck Monte Carlo 리포트")
    lines.append("")
    lines.append(f"runs per scenario: `{runs}`")
    lines.append(f"seed base: `{seed}`")
    lines.append("")
    lines.append("| 시나리오 | 주요 판정률 | 평균 auth margin | 평균 m_eff | 평균 physical | 평균 EV_attack |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for summary in summaries:
        rates = ", ".join(f"{decision}:{rate:.0%}" for decision, rate in summary.decision_rates.items())
        lines.append(
            f"| {summary.name} | {rates} | {summary.avg_auth_margin:.2f} | "
            f"{summary.avg_effective_witnesses:.2f} | {summary.avg_physical_assurance:.2f} | "
            f"{summary.avg_attack_ev:.2f} |"
        )
    lines.append("")
    lines.append("## 해석")
    lines.append("")
    lines.append("- 판정률이 seed에 따라 크게 흔들리는 시나리오는 UI보다 parameter calibration이 먼저다.")
    lines.append("- 평균 auth margin이 음수이면 즉시 승인 후보가 아니다.")
    lines.append("- 평균 physical이 낮으면 실측 없이도 background/fallback UX를 먼저 검증해야 한다.")
    lines.append("- 평균 EV_attack이 양수이면 보류/거절이 아니라 protocol parameter를 다시 설계해야 한다.")
    lines.append("")
    return "\n".join(lines)
