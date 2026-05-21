"""Resumable long-running simulation with timestamped event logs and HTML visualization."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .scenarios import SCENARIOS, Scenario
from .simulator import ScenarioResult, simulate_many


@dataclass(frozen=True)
class LongRunPaths:
    state_dir: Path

    @property
    def checkpoint(self) -> Path:
        return self.state_dir / "checkpoint.json"

    @property
    def events(self) -> Path:
        return self.state_dir / "events.jsonl"

    @property
    def progress_html(self) -> Path:
        return self.state_dir / "progress.html"


def utc_timestamp() -> str:
    return datetime.now(UTC).isoformat()


def initial_checkpoint(*, total_runs: int, seed: int) -> dict[str, object]:
    return {
        "started_at": utc_timestamp(),
        "updated_at": utc_timestamp(),
        "total_runs": total_runs,
        "completed_runs": 0,
        "seed": seed,
        "aggregates": {},
    }


def run_resumable_simulation(
    *,
    total_runs: int,
    seed: int,
    state_dir: Path,
    report_every: int = 25,
    stop_after: int | None = None,
    scenarios: tuple[Scenario, ...] = SCENARIOS,
) -> dict[str, object]:
    if total_runs <= 0:
        raise ValueError("total_runs must be positive")
    if report_every <= 0:
        raise ValueError("report_every must be positive")

    paths = LongRunPaths(state_dir)
    paths.state_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = _load_checkpoint(paths) or initial_checkpoint(total_runs=total_runs, seed=seed)
    checkpoint["total_runs"] = total_runs
    checkpoint["seed"] = seed

    completed = int(checkpoint["completed_runs"])
    iterations_this_call = 0
    for run_index in range(completed, total_runs):
        timestamp = utc_timestamp()
        results = simulate_many(scenarios, seed=seed + run_index)
        _append_events(paths, run_index=run_index, timestamp=timestamp, results=results)
        _update_aggregates(checkpoint, results)
        checkpoint["completed_runs"] = run_index + 1
        checkpoint["updated_at"] = timestamp
        iterations_this_call += 1

        if iterations_this_call % report_every == 0:
            _save_checkpoint(paths, checkpoint)
            write_progress_html(paths, checkpoint)
            print(f"[{timestamp}] completed {checkpoint['completed_runs']}/{total_runs}")

        if stop_after is not None and iterations_this_call >= stop_after:
            break

    _save_checkpoint(paths, checkpoint)
    write_progress_html(paths, checkpoint)
    return checkpoint


def _load_checkpoint(paths: LongRunPaths) -> dict[str, object] | None:
    if not paths.checkpoint.exists():
        return None
    return json.loads(paths.checkpoint.read_text(encoding="utf-8"))


def _save_checkpoint(paths: LongRunPaths, checkpoint: dict[str, object]) -> None:
    tmp = paths.checkpoint.with_suffix(".tmp")
    tmp.write_text(json.dumps(checkpoint, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(paths.checkpoint)


def _append_events(paths: LongRunPaths, *, run_index: int, timestamp: str, results: list[ScenarioResult]) -> None:
    with paths.events.open("a", encoding="utf-8") as handle:
        for result in results:
            event = {
                "timestamp": timestamp,
                "run_index": run_index,
                "scenario": result.name,
                "region": result.region,
                "decision": result.decision,
                "auth_score": result.auth_score,
                "threshold": result.threshold,
                "effective_witnesses": result.effective_witnesses,
                "physical_assurance": result.physical_assurance,
                "platform_profile": result.platform_profile,
                "attack_ev": result.attack_ev,
                "p_fake": result.p_fake,
            }
            handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")


def _update_aggregates(checkpoint: dict[str, object], results: list[ScenarioResult]) -> None:
    aggregates = checkpoint.setdefault("aggregates", {})
    assert isinstance(aggregates, dict)
    for result in results:
        item = aggregates.setdefault(
            result.name,
            {
                "runs": 0,
                "decisions": {},
                "auth_margin_sum": 0.0,
                "effective_witnesses_sum": 0.0,
                "physical_assurance_sum": 0.0,
                "attack_ev_sum": 0.0,
            },
        )
        item["runs"] += 1
        decisions = item["decisions"]
        decisions[result.decision] = decisions.get(result.decision, 0) + 1
        item["auth_margin_sum"] += result.auth_score - result.threshold
        item["effective_witnesses_sum"] += result.effective_witnesses
        item["physical_assurance_sum"] += result.physical_assurance
        item["attack_ev_sum"] += result.attack_ev


def write_progress_html(paths: LongRunPaths, checkpoint: dict[str, object]) -> None:
    total = int(checkpoint["total_runs"])
    completed = int(checkpoint["completed_runs"])
    percent = 100.0 * completed / max(1, total)
    rows = _aggregate_rows(checkpoint)
    html = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="10">
  <title>ShakeCheck Simulation Progress</title>
  <style>
    body {{ font-family: Segoe UI, sans-serif; margin: 32px; background: #f6f2ea; color: #24211d; }}
    .bar {{ width: 100%; height: 24px; background: #ddd1bd; border-radius: 999px; overflow: hidden; }}
    .fill {{ height: 100%; width: {percent:.2f}%; background: linear-gradient(90deg, #0f766e, #d97706); }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 24px; background: white; }}
    th, td {{ border: 1px solid #e5dccd; padding: 8px 10px; text-align: left; }}
    th {{ background: #efe7da; }}
    code {{ background: #efe7da; padding: 2px 5px; border-radius: 4px; }}
    .smallbar {{ width: 140px; height: 10px; background: #e5dccd; border-radius: 999px; display: inline-block; overflow: hidden; }}
    .smallfill {{ display: block; height: 100%; background: #0f766e; }}
  </style>
</head>
<body>
  <h1>ShakeCheck Long Simulation</h1>
  <p>Started: <code>{checkpoint['started_at']}</code></p>
  <p>Updated: <code>{checkpoint['updated_at']}</code></p>
  <h2>Overall Progress: {completed}/{total} ({percent:.1f}%)</h2>
  <div class="bar"><div class="fill"></div></div>
  <h2>Scenario Summary</h2>
  <table>
    <tr><th>Scenario</th><th>Runs</th><th>Top Decision</th><th>Decision Mix</th><th>Avg Auth Margin</th><th>Avg m_eff</th><th>Avg Physical</th><th>Avg EV</th></tr>
    {''.join(rows)}
  </table>
  <p>Files: <code>{paths.checkpoint.name}</code>, <code>{paths.events.name}</code>, <code>{paths.progress_html.name}</code></p>
</body>
</html>
"""
    paths.progress_html.write_text(html, encoding="utf-8")


def _aggregate_rows(checkpoint: dict[str, object]) -> list[str]:
    aggregates = checkpoint.get("aggregates", {})
    assert isinstance(aggregates, dict)
    rows: list[str] = []
    for scenario, item in sorted(aggregates.items()):
        runs = max(1, int(item["runs"]))
        decisions = item["decisions"]
        top_decision = max(decisions.items(), key=lambda entry: entry[1])[0] if decisions else "-"
        mix = " ".join(
            f"{decision}<span class='smallbar'><span class='smallfill' style='width:{100 * count / runs:.1f}%'></span></span>{100 * count / runs:.0f}%"
            for decision, count in sorted(decisions.items())
        )
        rows.append(
            "<tr>"
            f"<td>{scenario}</td>"
            f"<td>{runs}</td>"
            f"<td>{top_decision}</td>"
            f"<td>{mix}</td>"
            f"<td>{item['auth_margin_sum'] / runs:.2f}</td>"
            f"<td>{item['effective_witnesses_sum'] / runs:.2f}</td>"
            f"<td>{item['physical_assurance_sum'] / runs:.2f}</td>"
            f"<td>{item['attack_ev_sum'] / runs:.2f}</td>"
            "</tr>"
        )
    return rows
