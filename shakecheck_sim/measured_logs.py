"""Import and evaluate measured physical-layer logs.

Expected CSV columns:
session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge

Optional CSV column:
environment_group

Labels are "honest", "relay", or "unknown". Raw device identifiers are not
part of this schema by design.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .sensor_physics import RadioEnvironment, infer_distance


@dataclass(frozen=True)
class SensorLogRow:
    session_id: str
    label: str
    distance_m: float
    claimed_distance_m: float
    rssi_dbm: float
    latency_ms: float
    active_challenge: bool
    environment_group: str = "default"


@dataclass(frozen=True)
class ObservedSessionResult:
    session_id: str
    environment_group: str
    label: str
    sample_count: int
    mean_rssi_dbm: float
    rssi_std_db: float
    inferred_distance_m: float
    distance_consistency: float
    mean_latency_ms: float
    latency_consistency: float
    relay_resistance: float
    verdict: str


@dataclass(frozen=True)
class SensorCalibrationSummary:
    sessions: int
    honest_sessions: int
    relay_sessions: int
    false_accept_rate: float
    relay_nonreject_rate: float
    false_reject_rate: float
    pending_rate: float
    avg_honest_score: float
    avg_relay_score: float


@dataclass(frozen=True)
class ThresholdEvaluation:
    threshold: float
    false_accept_rate: float
    false_reject_rate: float
    pending_rate: float
    cost: float


@dataclass(frozen=True)
class ProportionInterval:
    observed: float
    lower: float
    upper: float
    successes: int
    trials: int


@dataclass(frozen=True)
class StratifiedRiskSummary:
    environment_group: str
    sessions: int
    honest_sessions: int
    relay_sessions: int
    false_accept_rate: float
    relay_nonreject_rate: float
    false_reject_rate: float
    avg_honest_score: float
    avg_relay_score: float


def load_sensor_csv(path: str | Path) -> list[SensorLogRow]:
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [_row_from_dict(row) for row in reader]


def evaluate_observed_sessions(
    rows: Iterable[SensorLogRow],
    *,
    env: RadioEnvironment | None = None,
) -> list[ObservedSessionResult]:
    env = env or RadioEnvironment()
    buckets: dict[str, list[SensorLogRow]] = {}
    for row in rows:
        buckets.setdefault(row.session_id, []).append(row)

    results: list[ObservedSessionResult] = []
    for session_id, session_rows in sorted(buckets.items()):
        mean_rssi = _avg(row.rssi_dbm for row in session_rows)
        rssi_std = _std(row.rssi_dbm for row in session_rows)
        mean_latency = _avg(row.latency_ms for row in session_rows)
        claimed_distance = _avg(row.claimed_distance_m for row in session_rows)
        active_challenge = any(row.active_challenge for row in session_rows)
        inferred = infer_distance(mean_rssi, env=env)
        distance_error = abs(math.log(max(0.25, inferred) / max(0.25, claimed_distance)))
        distance_consistency = _clamp(math.exp(-distance_error))
        expected_latency = env.challenge_base_ms + claimed_distance * 0.02
        latency_error = max(0.0, mean_latency - expected_latency)
        latency_consistency = _clamp(math.exp(-latency_error / 45.0))
        active_bonus = 0.18 if active_challenge else -0.12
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
        labels = {row.label for row in session_rows}
        label = labels.pop() if len(labels) == 1 else "unknown"
        environment_groups = {row.environment_group for row in session_rows}
        environment_group = environment_groups.pop() if len(environment_groups) == 1 else "mixed"
        results.append(
            ObservedSessionResult(
                session_id=session_id,
                environment_group=environment_group,
                label=label,
                sample_count=len(session_rows),
                mean_rssi_dbm=mean_rssi,
                rssi_std_db=rssi_std,
                inferred_distance_m=inferred,
                distance_consistency=distance_consistency,
                mean_latency_ms=mean_latency,
                latency_consistency=latency_consistency,
                relay_resistance=relay_resistance,
                verdict=verdict,
            )
        )
    return results


def summarize_sensor_calibration(results: Iterable[ObservedSessionResult]) -> SensorCalibrationSummary:
    items = list(results)
    honest = [item for item in items if item.label == "honest"]
    relay = [item for item in items if item.label == "relay"]
    false_accepts = [item for item in relay if item.verdict == "PHYSICAL_OK"]
    relay_nonrejects = [item for item in relay if item.verdict != "PHYSICAL_REJECT"]
    false_rejects = [item for item in honest if item.verdict == "PHYSICAL_REJECT"]
    pending = [item for item in items if item.verdict == "PHYSICAL_PENDING"]
    return SensorCalibrationSummary(
        sessions=len(items),
        honest_sessions=len(honest),
        relay_sessions=len(relay),
        false_accept_rate=len(false_accepts) / max(1, len(relay)),
        relay_nonreject_rate=len(relay_nonrejects) / max(1, len(relay)),
        false_reject_rate=len(false_rejects) / max(1, len(honest)),
        pending_rate=len(pending) / max(1, len(items)),
        avg_honest_score=_avg(item.relay_resistance for item in honest) if honest else 0.0,
        avg_relay_score=_avg(item.relay_resistance for item in relay) if relay else 0.0,
    )


def stratify_sensor_risk(results: Iterable[ObservedSessionResult]) -> list[StratifiedRiskSummary]:
    buckets: dict[str, list[ObservedSessionResult]] = {}
    for result in results:
        buckets.setdefault(result.environment_group, []).append(result)
    summaries: list[StratifiedRiskSummary] = []
    for environment_group, items in sorted(buckets.items()):
        honest = [item for item in items if item.label == "honest"]
        relay = [item for item in items if item.label == "relay"]
        false_accepts = [item for item in relay if item.verdict == "PHYSICAL_OK"]
        relay_nonrejects = [item for item in relay if item.verdict != "PHYSICAL_REJECT"]
        false_rejects = [item for item in honest if item.verdict == "PHYSICAL_REJECT"]
        summaries.append(
            StratifiedRiskSummary(
                environment_group=environment_group,
                sessions=len(items),
                honest_sessions=len(honest),
                relay_sessions=len(relay),
                false_accept_rate=len(false_accepts) / max(1, len(relay)),
                relay_nonreject_rate=len(relay_nonrejects) / max(1, len(relay)),
                false_reject_rate=len(false_rejects) / max(1, len(honest)),
                avg_honest_score=_avg(item.relay_resistance for item in honest) if honest else 0.0,
                avg_relay_score=_avg(item.relay_resistance for item in relay) if relay else 0.0,
            )
        )
    return summaries


def worst_stratified_risk(results: Iterable[ObservedSessionResult]) -> StratifiedRiskSummary | None:
    summaries = stratify_sensor_risk(results)
    if not summaries:
        return None
    return max(
        summaries,
        key=lambda item: (item.false_accept_rate, item.relay_nonreject_rate, item.false_reject_rate, -item.sessions),
    )


def sweep_instant_thresholds(
    results: Iterable[ObservedSessionResult],
    *,
    thresholds: Iterable[float] | None = None,
    false_accept_weight: float = 8.0,
    false_reject_weight: float = 1.0,
    pending_weight: float = 0.35,
    reject_threshold: float = 0.50,
) -> list[ThresholdEvaluation]:
    items = list(results)
    thresholds = thresholds or (0.60, 0.65, 0.70, 0.75, 0.78, 0.80, 0.85, 0.90)
    honest = [item for item in items if item.label == "honest"]
    relay = [item for item in items if item.label == "relay"]
    evaluations: list[ThresholdEvaluation] = []
    for threshold in thresholds:
        false_accepts = [item for item in relay if item.relay_resistance >= threshold]
        false_rejects = [item for item in honest if item.relay_resistance < reject_threshold]
        pending = [
            item
            for item in items
            if reject_threshold <= item.relay_resistance < threshold
        ]
        false_accept_rate = len(false_accepts) / max(1, len(relay))
        false_reject_rate = len(false_rejects) / max(1, len(honest))
        pending_rate = len(pending) / max(1, len(items))
        cost = (
            false_accept_weight * false_accept_rate
            + false_reject_weight * false_reject_rate
            + pending_weight * pending_rate
        )
        evaluations.append(
            ThresholdEvaluation(
                threshold=threshold,
                false_accept_rate=false_accept_rate,
                false_reject_rate=false_reject_rate,
                pending_rate=pending_rate,
                cost=cost,
            )
        )
    return evaluations


def recommend_instant_threshold(results: Iterable[ObservedSessionResult]) -> ThresholdEvaluation:
    evaluations = sweep_instant_thresholds(results)
    return min(evaluations, key=lambda item: (item.cost, item.false_accept_rate, item.false_reject_rate, item.threshold))


def wilson_interval(successes: int, trials: int, *, z: float = 1.96) -> ProportionInterval:
    if trials <= 0:
        return ProportionInterval(0.0, 0.0, 1.0, successes, trials)
    p_hat = successes / trials
    denom = 1.0 + (z * z) / trials
    center = (p_hat + (z * z) / (2.0 * trials)) / denom
    margin = (
        z
        * math.sqrt((p_hat * (1.0 - p_hat) / trials) + (z * z) / (4.0 * trials * trials))
        / denom
    )
    return ProportionInterval(
        observed=p_hat,
        lower=max(0.0, center - margin),
        upper=min(1.0, center + margin),
        successes=successes,
        trials=trials,
    )


def zero_observation_sample_size(*, target_upper_rate: float, confidence: float = 0.95) -> int:
    if not 0.0 < target_upper_rate < 1.0:
        raise ValueError("target_upper_rate must be between 0 and 1")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between 0 and 1")
    return math.ceil(math.log(1.0 - confidence) / math.log(1.0 - target_upper_rate))


def built_in_sensor_rows() -> list[SensorLogRow]:
    rows: list[SensorLogRow] = []
    for index, rssi in enumerate((-64.1, -63.2, -66.0, -62.8, -65.5, -64.0)):
        rows.append(SensorLogRow("honest-near-1", "honest", 2.0, 2.2, rssi, 19.0 + index % 2, True, "indoor-open"))
    for index, rssi in enumerate((-70.2, -72.1, -68.8, -71.5, -69.7, -70.5)):
        rows.append(SensorLogRow("honest-room-1", "honest", 5.0, 5.5, rssi, 21.0 + index % 3, True, "indoor-open"))
    for index, rssi in enumerate((-91.0, -88.5, -93.2, -89.7, -92.4, -90.3)):
        rows.append(SensorLogRow("relay-long-1", "relay", 45.0, 2.0, rssi, 155.0 + index * 4, True, "outdoor-long"))
    for index, rssi in enumerate((-79.0, -76.5, -81.2, -78.7, -82.4, -80.3)):
        rows.append(SensorLogRow("relay-soft-1", "relay", 18.0, 6.0, rssi, 58.0 + index * 2, True, "indoor-obstructed"))
    return rows


def render_sensor_calibration_report(path: str | Path | None = None) -> str:
    rows = load_sensor_csv(path) if path else built_in_sensor_rows()
    results = evaluate_observed_sessions(rows)
    summary = summarize_sensor_calibration(results)
    threshold_evaluations = sweep_instant_thresholds(results)
    recommended = recommend_instant_threshold(results)
    strata = stratify_sensor_risk(results)
    worst_stratum = worst_stratified_risk(results)
    relay = [item for item in results if item.label == "relay"]
    honest = [item for item in results if item.label == "honest"]
    false_accepts = [item for item in relay if item.relay_resistance >= recommended.threshold]
    false_rejects = [item for item in honest if item.relay_resistance < 0.50]
    false_accept_ci = wilson_interval(len(false_accepts), len(relay))
    false_reject_ci = wilson_interval(len(false_rejects), len(honest))
    lines = [
        "# ShakeCheck Sensor Calibration Report",
        "",
        "목적: 실제 또는 샘플 CSV 센서 로그를 세션 단위로 집계해 physical proof의 false accept/false reject를 계산한다.",
        "",
        "## 1. 데이터 스키마",
        "",
        "`session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge`",
        "",
        "선택 필드: `environment_group`",
        "",
        "이 스키마에는 raw device id, raw MAC, 위치 이력, 사회적 연결이 포함되지 않는다.",
        "",
        "## 2. 요약",
        "",
        "| metric | value |",
        "|---|---:|",
        f"| sessions | {summary.sessions} |",
        f"| honest sessions | {summary.honest_sessions} |",
        f"| relay sessions | {summary.relay_sessions} |",
        f"| false accept rate | {summary.false_accept_rate:.1%} |",
        f"| relay nonreject rate | {summary.relay_nonreject_rate:.1%} |",
        f"| false reject rate | {summary.false_reject_rate:.1%} |",
        f"| pending rate | {summary.pending_rate:.1%} |",
        f"| avg honest score | {summary.avg_honest_score:.3f} |",
        f"| avg relay score | {summary.avg_relay_score:.3f} |",
        f"| recommended instant threshold | {recommended.threshold:.2f} |",
        f"| false accept 95% CI at recommended threshold | {false_accept_ci.lower:.1%} - {false_accept_ci.upper:.1%} |",
        f"| false reject 95% CI at recommended threshold | {false_reject_ci.lower:.1%} - {false_reject_ci.upper:.1%} |",
        f"| worst environment group | {worst_stratum.environment_group if worst_stratum else 'n/a'} |",
        "",
        "## 3. 세션별 결과",
        "",
        "| session | group | label | samples | score | verdict | inferred m | latency ms |",
        "|---|---|---|---:|---:|---|---:|---:|",
    ]
    for result in results:
        lines.append(
            f"| {result.session_id} | {result.environment_group} | {result.label} | {result.sample_count} | "
            f"{result.relay_resistance:.3f} | {result.verdict} | "
            f"{result.inferred_distance_m:.2f} | {result.mean_latency_ms:.1f} |"
        )
    lines.extend(
        [
            "",
            "## 4. Threshold sweep",
            "",
            "| instant threshold | false accept | false reject | pending | weighted cost |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for item in threshold_evaluations:
        lines.append(
            f"| {item.threshold:.2f} | {item.false_accept_rate:.1%} | "
            f"{item.false_reject_rate:.1%} | {item.pending_rate:.1%} | {item.cost:.3f} |"
        )
    lines.extend(
        [
            "",
            "## 5. Stratified risk",
            "",
            "| group | sessions | honest | relay | false accept | relay nonreject | false reject | avg honest | avg relay |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in strata:
        lines.append(
            f"| {item.environment_group} | {item.sessions} | {item.honest_sessions} | {item.relay_sessions} | "
            f"{item.false_accept_rate:.1%} | {item.relay_nonreject_rate:.1%} | {item.false_reject_rate:.1%} | "
            f"{item.avg_honest_score:.3f} | {item.avg_relay_score:.3f} |"
        )
    lines.extend(
        [
            "",
            "환경별 그룹은 coarse test condition만 담아야 하며, 위치 이력이나 안정 기기 식별자를 포함하면 안 된다. 공개 승인 기준은 전체 평균이 아니라 최악 그룹이 목표 위험을 통과해야 한다.",
            "",
            "## 6. Sample size guardrail",
            "",
            "| 목표 주장 | 실패 0건일 때 필요한 공격/정상 세션 수 |",
            "|---|---:|",
            f"| false accept < 5% with 95% confidence | {zero_observation_sample_size(target_upper_rate=0.05)} |",
            f"| false accept < 1% with 95% confidence | {zero_observation_sample_size(target_upper_rate=0.01)} |",
            f"| false accept < 0.1% with 95% confidence | {zero_observation_sample_size(target_upper_rate=0.001)} |",
            "",
            "실패가 0건이어도 표본이 작으면 안전을 주장할 수 없다. 위 표는 독립 표본이라는 단순 가정에서 필요한 최소 규모다.",
            "",
            "## 7. 개발 판단",
            "",
            "- false accept가 높으면 즉시 승인 threshold를 올리고 active challenge 또는 UWB/QR fallback을 요구해야 한다.",
            "- false reject가 높으면 결제 실패가 아니라 pending/fallback UX로 흡수해야 한다.",
            "- 권장 threshold는 false accept를 false reject보다 훨씬 비싸게 보는 비용 함수로 선택한다.",
            "- confidence interval 상한이 목표 위험보다 낮아지기 전까지 공개 결제망의 즉시 승인을 주장하면 안 된다.",
            "- 환경별 최악 그룹이 기준을 통과하지 못하면 전체 평균이 좋아도 public rollout을 막아야 한다.",
            "- 이 리포트가 Android/iOS 실측 로그로 주기적으로 갱신되어야 공개 결제망 파라미터를 주장할 수 있다.",
        ]
    )
    return "\n".join(lines) + "\n"


def _row_from_dict(row: dict[str, str]) -> SensorLogRow:
    return SensorLogRow(
        session_id=row["session_id"],
        label=row.get("label", "unknown"),
        distance_m=float(row["distance_m"]),
        claimed_distance_m=float(row["claimed_distance_m"]),
        rssi_dbm=float(row["rssi_dbm"]),
        latency_ms=float(row["latency_ms"]),
        active_challenge=row.get("active_challenge", "true").lower() in {"1", "true", "yes", "y"},
        environment_group=row.get("environment_group", "default") or "default",
    )


def _avg(values: Iterable[float]) -> float:
    items = list(values)
    return sum(items) / max(1, len(items))


def _std(values: Iterable[float]) -> float:
    items = list(values)
    mean = _avg(items)
    return math.sqrt(sum((item - mean) ** 2 for item in items) / max(1, len(items)))


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
