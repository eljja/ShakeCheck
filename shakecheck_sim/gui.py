"""Static GUI export for ShakeCheck synthetic simulations."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime

from .campaigns import DEFAULT_CAMPAIGNS, SyntheticCampaign, apply_campaigns
from .monte_carlo import run_monte_carlo
from .scenarios import SCENARIOS, Scenario
from .simulator import ScenarioResult, simulate_many
from .synthetic import PLATFORM_PROFILES


def build_gui_payload(
    *,
    seed: int = 42,
    runs: int = 80,
    scenarios: tuple[Scenario, ...] = SCENARIOS,
    campaigns: tuple[SyntheticCampaign, ...] = DEFAULT_CAMPAIGNS,
) -> dict[str, object]:
    if runs <= 0:
        raise ValueError("runs must be positive")
    events: list[dict[str, object]] = []
    campaign_scenarios = apply_campaigns(scenarios, campaigns)
    for campaign in campaigns:
        active_scenarios = campaign_scenarios[campaign.name]
        for offset in range(runs):
            for result in simulate_many(active_scenarios, seed=seed + offset):
                events.append(_result_payload(result, run_index=offset, campaign=campaign.name))

    summaries = run_monte_carlo(scenarios=scenarios, runs=runs, seed=seed)
    campaign_metrics = _campaign_metrics(events)
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "seed": seed,
        "runs": runs,
        "scenarios": [scenario.name for scenario in scenarios],
        "campaigns": [asdict(campaign) for campaign in campaigns],
        "profiles": {name: asdict(profile) for name, profile in PLATFORM_PROFILES.items()},
        "summaries": [asdict(summary) for summary in summaries],
        "campaign_metrics": campaign_metrics,
        "events": events,
    }


def render_simulator_gui(*, seed: int = 42, runs: int = 80) -> str:
    payload_json = json.dumps(build_gui_payload(seed=seed, runs=runs), ensure_ascii=False, separators=(",", ":"))
    return _HTML_TEMPLATE.replace("__SHAKECHECK_PAYLOAD__", payload_json)


def _result_payload(result: ScenarioResult, *, run_index: int, campaign: str) -> dict[str, object]:
    return {
        "run_index": run_index,
        "campaign": campaign,
        "scenario": result.name,
        "region": result.region,
        "decision": result.decision,
        "platform_profile": result.platform_profile,
        "auth_score": round(result.auth_score, 6),
        "threshold": round(result.threshold, 6),
        "auth_margin": round(result.auth_score - result.threshold, 6),
        "effective_witnesses": round(result.effective_witnesses, 6),
        "context_score": round(result.context_score, 6),
        "physical_assurance": round(result.physical_assurance, 6),
        "relay_resistance": round(result.relay_resistance, 6),
        "cluster_confidence": round(result.cluster_confidence, 6),
        "platform_reliability": round(result.platform_reliability, 6),
        "p_fake": round(result.p_fake, 10),
        "attack_ev": round(result.attack_ev, 6),
        "max_limit": round(result.max_limit, 6),
        "expected_ambient_devices": round(result.expected_ambient_devices, 6),
        "expected_signed_witnesses": round(result.expected_signed_witnesses, 6),
        "sampled_signed_witnesses": result.sampled_signed_witnesses,
        "synthetic_observations": result.synthetic_observations,
        "synthetic_vendor_buckets": result.synthetic_vendor_buckets,
        "synthetic_rssi_spread": result.synthetic_rssi_spread,
        "notes": list(result.notes),
    }


def _campaign_metrics(events: list[dict[str, object]]) -> list[dict[str, object]]:
    campaigns = sorted({str(event["campaign"]) for event in events})
    rows: list[dict[str, object]] = []
    for campaign in campaigns:
        selected = [event for event in events if event["campaign"] == campaign]
        count = len(selected)
        instant = [event for event in selected if event["decision"] == "INSTANT_OK"]
        reject = [event for event in selected if event["decision"] == "REJECT_OR_ESCROW"]
        unsafe = [event for event in instant if float(event["attack_ev"]) > 0 or float(event["p_fake"]) > 0.0001]
        friction = [
            event
            for event in selected
            if event["decision"] != "INSTANT_OK"
            and float(event["auth_margin"]) > 0
            and float(event["physical_assurance"]) >= 0.6
            and float(event["attack_ev"]) < 0
        ]
        rows.append(
            {
                "campaign": campaign,
                "events": count,
                "instant_rate": _rate(len(instant), count),
                "reject_rate": _rate(len(reject), count),
                "unsafe_instant_rate": _rate(len(unsafe), count),
                "friction_rate": _rate(len(friction), count),
                "avg_physical": _avg(selected, "physical_assurance"),
                "avg_attack_ev": _avg(selected, "attack_ev"),
                "avg_auth_margin": _avg(selected, "auth_margin"),
            }
        )
    return rows


def _rate(count: int, total: int) -> float:
    return count / total if total else 0.0


def _avg(events: list[dict[str, object]], key: str) -> float:
    return sum(float(event[key]) for event in events) / len(events) if events else 0.0


_HTML_TEMPLATE = r"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ShakeCheck Simulator GUI</title>
  <style>
    :root {
      --bg: #f7f8f5;
      --ink: #17201c;
      --muted: #66736e;
      --line: #dfe5df;
      --panel: #ffffff;
      --panel-2: #eef5ef;
      --accent: #127c62;
      --accent-2: #234fba;
      --warn: #b45f13;
      --bad: #a8333a;
      --shadow: 0 14px 42px rgba(21, 32, 28, 0.08);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--ink);
      letter-spacing: 0;
    }
    button, select, input { font: inherit; }
    .app {
      min-height: 100vh;
      display: grid;
      grid-template-columns: 280px minmax(0, 1fr);
    }
    .sidebar {
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      padding: 24px 20px;
      background: #10221c;
      color: #eef8f3;
      display: flex;
      flex-direction: column;
      gap: 22px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      min-height: 44px;
    }
    .mark {
      width: 38px;
      height: 38px;
      display: grid;
      place-items: center;
      background: #2ee0a6;
      color: #10221c;
      border-radius: 8px;
      font-weight: 800;
    }
    .brand h1 {
      margin: 0;
      font-size: 18px;
      line-height: 1.15;
      font-weight: 760;
    }
    .brand p {
      margin: 3px 0 0;
      font-size: 12px;
      color: #a9bbb4;
    }
    .control-group {
      display: grid;
      gap: 10px;
    }
    .section-title {
      padding-top: 8px;
      border-top: 1px solid rgba(238, 248, 243, 0.14);
      color: #e8f6f1;
      font-size: 12px;
      font-weight: 800;
    }
    label {
      display: block;
      font-size: 12px;
      font-weight: 700;
      color: #bad0c7;
    }
    select, input[type="range"] {
      width: 100%;
    }
    select {
      min-height: 38px;
      padding: 0 10px;
      border: 1px solid rgba(238, 248, 243, 0.18);
      border-radius: 7px;
      color: #eef8f3;
      background: #18332a;
      outline: none;
    }
    .number-input {
      min-height: 38px;
      width: 100%;
      padding: 0 10px;
      border: 1px solid rgba(238, 248, 243, 0.18);
      border-radius: 7px;
      color: #eef8f3;
      background: #18332a;
      outline: none;
    }
    .range-row {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .range-value {
      width: 42px;
      text-align: right;
      font-size: 12px;
      color: #e1eee9;
    }
    .side-note {
      margin-top: auto;
      padding-top: 18px;
      border-top: 1px solid rgba(238, 248, 243, 0.14);
      color: #a9bbb4;
      font-size: 12px;
      line-height: 1.5;
    }
    .main {
      padding: 28px;
      min-width: 0;
    }
    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 18px;
      margin-bottom: 20px;
    }
    .title h2 {
      margin: 0;
      font-size: 28px;
      line-height: 1.15;
      font-weight: 780;
    }
    .title p {
      margin: 8px 0 0;
      color: var(--muted);
      max-width: 760px;
      line-height: 1.45;
      font-size: 14px;
    }
    .meta {
      min-width: 210px;
      text-align: right;
      color: var(--muted);
      font-size: 12px;
      line-height: 1.6;
    }
    .cards {
      display: grid;
      grid-template-columns: repeat(8, minmax(112px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .card, .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }
    .card {
      padding: 15px;
      min-height: 92px;
    }
    .card .label {
      font-size: 12px;
      color: var(--muted);
      font-weight: 700;
    }
    .card .value {
      margin-top: 8px;
      font-size: 25px;
      font-weight: 780;
      line-height: 1;
    }
    .card .sub {
      margin-top: 8px;
      color: var(--muted);
      font-size: 12px;
      line-height: 1.35;
    }
    .action-button {
      min-height: 38px;
      padding: 0 12px;
      border: 1px solid rgba(238, 248, 243, 0.18);
      border-radius: 7px;
      color: #10221c;
      background: #2ee0a6;
      font-weight: 780;
      cursor: pointer;
    }
    .action-button:hover {
      background: #64efbf;
    }
    .button-stack {
      display: grid;
      gap: 8px;
    }
    .secondary-button {
      min-height: 36px;
      padding: 0 12px;
      border: 1px solid rgba(238, 248, 243, 0.18);
      border-radius: 7px;
      color: #eef8f3;
      background: #18332a;
      font-weight: 760;
      cursor: pointer;
    }
    .secondary-button:hover {
      background: #214337;
    }
    .grid {
      display: grid;
      grid-template-columns: minmax(0, 1.25fr) minmax(340px, 0.75fr);
      gap: 16px;
      align-items: start;
    }
    .matrix {
      margin-top: 16px;
    }
    .compare {
      margin-top: 16px;
    }
    .panel {
      overflow: hidden;
    }
    .panel-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 16px 18px;
      border-bottom: 1px solid var(--line);
      background: #fbfcfa;
    }
    .panel-head h3 {
      margin: 0;
      font-size: 15px;
      font-weight: 780;
    }
    .panel-head span {
      color: var(--muted);
      font-size: 12px;
    }
    .chart {
      padding: 16px 18px;
      display: grid;
      gap: 12px;
    }
    .bar-row {
      display: grid;
      grid-template-columns: 170px minmax(120px, 1fr) 54px;
      gap: 10px;
      align-items: center;
      font-size: 12px;
    }
    .bar-track {
      height: 12px;
      background: #e8eee8;
      border-radius: 999px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: var(--accent);
      transition: width 160ms ease;
    }
    .bar-fill.warn { background: var(--warn); }
    .bar-fill.bad { background: var(--bad); }
    .table-wrap {
      max-height: 540px;
      overflow: auto;
    }
    .matrix .table-wrap {
      max-height: none;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
    }
    th {
      position: sticky;
      top: 0;
      z-index: 1;
      background: #eef5ef;
      color: #43514c;
      text-align: left;
      font-weight: 760;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
    }
    td {
      padding: 10px 12px;
      border-bottom: 1px solid #edf1ed;
      vertical-align: top;
    }
    tr {
      cursor: pointer;
    }
    tr:hover td, tr.selected td {
      background: #f1f8f4;
    }
    .decision {
      display: inline-flex;
      align-items: center;
      min-height: 24px;
      padding: 0 8px;
      border-radius: 6px;
      font-weight: 760;
      font-size: 11px;
      color: #10221c;
      background: #dff5ec;
      white-space: nowrap;
    }
    .decision.pending { background: #f5ead8; color: #6c3c08; }
    .decision.reject { background: #f5dddd; color: #7f1f28; }
    .decision.limited { background: #e5e9f8; color: #1b3d94; }
    .detail {
      padding: 18px;
      display: grid;
      gap: 16px;
    }
    .detail h4 {
      margin: 0;
      font-size: 18px;
      line-height: 1.25;
    }
    .detail-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      min-height: 26px;
      padding: 0 9px;
      border-radius: 6px;
      background: var(--panel-2);
      color: #42534d;
      font-size: 12px;
      font-weight: 700;
    }
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }
    .metric {
      padding: 12px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fbfcfa;
    }
    .metric span {
      display: block;
      color: var(--muted);
      font-size: 11px;
      font-weight: 760;
    }
    .metric strong {
      display: block;
      margin-top: 6px;
      font-size: 19px;
    }
    .notes {
      margin: 0;
      padding-left: 18px;
      color: #4d5b56;
      line-height: 1.5;
      font-size: 13px;
    }
    .timeline {
      display: grid;
      grid-template-columns: repeat(40, minmax(4px, 1fr));
      gap: 3px;
    }
    .tick {
      height: 18px;
      border-radius: 3px;
      background: var(--accent);
    }
    .tick.pending { background: var(--warn); }
    .tick.reject { background: var(--bad); }
    .tick.limited { background: var(--accent-2); }
    .tick.policy-blocked {
      outline: 2px solid #f0c36a;
      outline-offset: -2px;
    }
    .empty {
      padding: 32px 18px;
      color: var(--muted);
      text-align: center;
      font-size: 13px;
    }

    @media (max-width: 1040px) {
      .app { grid-template-columns: 1fr; }
      .sidebar {
        position: static;
        height: auto;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .brand, .side-note { grid-column: 1 / -1; }
      .topbar { flex-direction: column; }
      .meta { text-align: left; }
      .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 620px) {
      .main { padding: 18px; }
      .sidebar { grid-template-columns: 1fr; padding: 18px; }
      .cards { grid-template-columns: 1fr; }
      .title h2 { font-size: 22px; }
      .bar-row { grid-template-columns: 1fr; }
      .metric-grid { grid-template-columns: 1fr; }
      .result-table th:nth-child(2), .result-table td:nth-child(2),
      .result-table th:nth-child(4), .result-table td:nth-child(4),
      .result-table th:nth-child(5), .result-table td:nth-child(5),
      .result-table th:nth-child(7), .result-table td:nth-child(7) { display: none; }
      .matrix-table th:nth-child(2), .matrix-table td:nth-child(2),
      .matrix-table th:nth-child(4), .matrix-table td:nth-child(4),
      .matrix-table th:nth-child(6), .matrix-table td:nth-child(6),
      .matrix-table th:nth-child(9), .matrix-table td:nth-child(9),
      .matrix-table th:nth-child(10), .matrix-table td:nth-child(10) { display: none; }
      .compare-table th:nth-child(2), .compare-table td:nth-child(2),
      .compare-table th:nth-child(5), .compare-table td:nth-child(5),
      .compare-table th:nth-child(7), .compare-table td:nth-child(7) { display: none; }
    }
  </style>
</head>
<body>
  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <div class="mark">SC</div>
        <div>
          <h1>ShakeCheck</h1>
          <p>Synthetic simulator GUI</p>
        </div>
      </div>
      <div class="control-group">
        <label for="runSelect">Run seed offset</label>
        <select id="runSelect"></select>
      </div>
      <div class="control-group">
        <label for="campaignSelect">Synthetic campaign</label>
        <select id="campaignSelect"></select>
      </div>
      <div class="control-group">
        <label for="scenarioSelect">Scenario</label>
        <select id="scenarioSelect"></select>
      </div>
      <div class="control-group">
        <label for="decisionSelect">Decision</label>
        <select id="decisionSelect"></select>
      </div>
      <div class="control-group">
        <label for="profileSelect">Synthetic profile</label>
        <select id="profileSelect"></select>
      </div>
      <div class="control-group">
        <label for="physicalRange">Minimum physical assurance</label>
        <div class="range-row">
          <input id="physicalRange" type="range" min="0" max="1" step="0.05" value="0">
          <span class="range-value" id="physicalValue">0.00</span>
        </div>
      </div>
      <div class="section-title">Policy Lab</div>
      <div class="control-group">
        <label for="policyPresetSelect">Policy preset</label>
        <select id="policyPresetSelect">
          <option value="balanced" selected>Balanced</option>
          <option value="permissive">Permissive</option>
          <option value="strict">Strict</option>
          <option value="venue">Venue gate</option>
          <option value="research">Research hardline</option>
          <option value="custom">Custom</option>
        </select>
      </div>
      <div class="control-group">
        <label for="policyPhysicalRange">Instant physical gate</label>
        <div class="range-row">
          <input id="policyPhysicalRange" type="range" min="0" max="1" step="0.05" value="0.60">
          <span class="range-value" id="policyPhysicalValue">0.60</span>
        </div>
      </div>
      <div class="control-group">
        <label for="policyPfakeSelect">Max P_fake</label>
        <select id="policyPfakeSelect">
          <option value="0.01">1e-2</option>
          <option value="0.0001" selected>1e-4</option>
          <option value="0.000001">1e-6</option>
          <option value="0.00000001">1e-8</option>
        </select>
      </div>
      <div class="control-group">
        <label for="policyMaxEv">Max attack EV</label>
        <input class="number-input" id="policyMaxEv" type="number" step="1" value="0">
      </div>
      <div class="control-group">
        <label for="sortSelect">Sort</label>
        <select id="sortSelect">
          <option value="risk">Highest risk first</option>
          <option value="physical">Physical assurance</option>
          <option value="margin">Auth margin</option>
          <option value="scenario">Scenario name</option>
        </select>
      </div>
      <div class="button-stack">
        <button class="action-button" id="exportCsv" type="button">Export visible CSV</button>
        <button class="secondary-button" id="exportJson" type="button">Export visible JSON</button>
        <button class="secondary-button" id="copyShareLink" type="button">Copy share link</button>
      </div>
      <div class="side-note">
        Static HTML. No server required. Values are generated from synthetic
        Android, iOS, fallback, and stationary-node priors embedded at export time.
      </div>
    </aside>
    <main class="main">
      <div class="topbar">
        <div class="title">
          <h2>Protocol Run Console</h2>
          <p>Compare synthetic encounter outcomes across density, platform, relay resistance, cluster confidence, and settlement risk. Click a row to inspect the generated proof conditions.</p>
        </div>
        <div class="meta" id="meta"></div>
      </div>

      <section class="cards">
        <div class="card"><div class="label">Visible events</div><div class="value" id="eventsCount">0</div><div class="sub" id="eventsSub">filtered rows</div></div>
        <div class="card"><div class="label">Instant rate</div><div class="value" id="instantRate">0%</div><div class="sub">payment-ready outcomes</div></div>
        <div class="card"><div class="label">Avg physical</div><div class="value" id="avgPhysical">0.00</div><div class="sub">synthetic assurance</div></div>
        <div class="card"><div class="label">Avg attack EV</div><div class="value" id="avgEv">0.00</div><div class="sub">lower is safer</div></div>
        <div class="card"><div class="label">Unsafe instant</div><div class="value" id="unsafeInstant">0</div><div class="sub">instant with bad risk proxy</div></div>
        <div class="card"><div class="label">Friction proxy</div><div class="value" id="frictionProxy">0</div><div class="sub">safe but not instant</div></div>
        <div class="card"><div class="label">Policy pass</div><div class="value" id="policyPassRate">0%</div><div class="sub">current gate</div></div>
        <div class="card"><div class="label">Profiles</div><div class="value" id="profileCount">0</div><div class="sub">synthetic priors</div></div>
      </section>

      <section class="grid">
        <div class="panel">
          <div class="panel-head">
            <h3>Scenario Results</h3>
            <span id="tableHint">Click a row for detail</span>
          </div>
          <div class="chart" id="decisionChart"></div>
          <div class="panel-head">
            <h3>Policy Blockers</h3>
            <span>Visible rows</span>
          </div>
          <div class="chart" id="blockerChart"></div>
          <div class="panel-head">
            <h3>Preset Sensitivity</h3>
            <span>Visible rows</span>
          </div>
          <div class="chart" id="policySensitivityChart"></div>
          <div class="table-wrap">
            <table class="result-table">
              <thead>
                <tr>
                  <th>Scenario</th>
                  <th>Campaign</th>
                  <th>Decision</th>
                  <th>Policy</th>
                  <th>Profile</th>
                  <th>Physical</th>
                  <th>Margin</th>
                  <th>EV</th>
                </tr>
              </thead>
              <tbody id="resultRows"></tbody>
            </table>
          </div>
        </div>
        <div class="panel">
          <div class="panel-head">
            <h3>Encounter Detail</h3>
            <span id="detailRun"></span>
          </div>
          <div id="detail" class="detail"></div>
        </div>
      </section>

      <section class="panel compare">
        <div class="panel-head">
          <h3>Scenario Campaign Compare</h3>
          <span id="scenarioCompareHint">Selected scenario across all campaigns</span>
        </div>
        <div class="table-wrap">
          <table class="compare-table">
            <thead>
              <tr>
                <th>Campaign</th>
                <th>Events</th>
                <th>Instant</th>
                <th>Policy pass</th>
                <th>Blocked instant</th>
                <th>Avg physical</th>
                <th>Worst EV</th>
                <th>Risk note</th>
              </tr>
            </thead>
            <tbody id="scenarioCompareRows"></tbody>
          </table>
        </div>
      </section>

      <section class="panel matrix">
        <div class="panel-head">
          <h3>Campaign Matrix</h3>
          <span>All runs, all scenarios</span>
        </div>
        <div class="table-wrap">
          <table class="matrix-table">
            <thead>
              <tr>
                <th>Campaign</th>
                <th>Events</th>
                <th>Instant</th>
                <th>Reject</th>
                <th>Unsafe instant</th>
                <th>Friction</th>
                <th>Policy pass</th>
                <th>Policy blocked</th>
                <th>Avg physical</th>
                <th>Avg EV</th>
              </tr>
            </thead>
            <tbody id="campaignRows"></tbody>
          </table>
        </div>
      </section>
    </main>
  </div>

  <script id="payload" type="application/json">__SHAKECHECK_PAYLOAD__</script>
  <script>
    const payload = JSON.parse(document.getElementById('payload').textContent);
    const state = {
      selectedId: null,
      run: '0',
      campaign: 'all',
      scenario: 'all',
      decision: 'all',
      profile: 'all',
      minPhysical: 0,
      policyPreset: 'balanced',
      policyPhysical: 0.60,
      policyPfake: 0.0001,
      policyMaxEv: 0,
      sort: 'risk'
    };

    const els = {
      runSelect: document.getElementById('runSelect'),
      campaignSelect: document.getElementById('campaignSelect'),
      scenarioSelect: document.getElementById('scenarioSelect'),
      decisionSelect: document.getElementById('decisionSelect'),
      profileSelect: document.getElementById('profileSelect'),
      physicalRange: document.getElementById('physicalRange'),
      physicalValue: document.getElementById('physicalValue'),
      policyPresetSelect: document.getElementById('policyPresetSelect'),
      policyPhysicalRange: document.getElementById('policyPhysicalRange'),
      policyPhysicalValue: document.getElementById('policyPhysicalValue'),
      policyPfakeSelect: document.getElementById('policyPfakeSelect'),
      policyMaxEv: document.getElementById('policyMaxEv'),
      sortSelect: document.getElementById('sortSelect'),
      rows: document.getElementById('resultRows'),
      detail: document.getElementById('detail'),
      detailRun: document.getElementById('detailRun'),
      chart: document.getElementById('decisionChart'),
      blockerChart: document.getElementById('blockerChart'),
      policySensitivityChart: document.getElementById('policySensitivityChart'),
      scenarioCompareRows: document.getElementById('scenarioCompareRows'),
      scenarioCompareHint: document.getElementById('scenarioCompareHint'),
      campaignRows: document.getElementById('campaignRows'),
      meta: document.getElementById('meta'),
      eventsCount: document.getElementById('eventsCount'),
      eventsSub: document.getElementById('eventsSub'),
      instantRate: document.getElementById('instantRate'),
      avgPhysical: document.getElementById('avgPhysical'),
      avgEv: document.getElementById('avgEv'),
      unsafeInstant: document.getElementById('unsafeInstant'),
      frictionProxy: document.getElementById('frictionProxy'),
      policyPassRate: document.getElementById('policyPassRate'),
      profileCount: document.getElementById('profileCount')
    };

    function init() {
      applyHashState();
      fillSelect(els.runSelect, [...new Set(payload.events.map(e => e.run_index))].map(v => [String(v), `run ${v}`]));
      fillSelect(els.campaignSelect, [['all', 'All campaigns'], ...payload.campaigns.map(c => [c.name, c.label])]);
      fillSelect(els.scenarioSelect, [['all', 'All scenarios'], ...payload.scenarios.map(s => [s, s])]);
      fillSelect(els.decisionSelect, [['all', 'All decisions'], ...[...new Set(payload.events.map(e => e.decision))].sort().map(d => [d, labelDecision(d)])]);
      fillSelect(els.profileSelect, [['all', 'All profiles'], ...Object.keys(payload.profiles).map(p => [p, p])]);

      els.meta.innerHTML = `seed <strong>${payload.seed}</strong><br>runs <strong>${payload.runs}</strong><br>generated <strong>${new Date(payload.generated_at).toLocaleString()}</strong>`;
      els.profileCount.textContent = Object.keys(payload.profiles).length;
      syncControls();

      els.runSelect.addEventListener('change', event => { state.run = event.target.value; render(); });
      els.campaignSelect.addEventListener('change', event => { state.campaign = event.target.value; state.selectedId = null; render(); });
      els.scenarioSelect.addEventListener('change', event => { state.scenario = event.target.value; state.selectedId = null; render(); });
      els.decisionSelect.addEventListener('change', event => { state.decision = event.target.value; state.selectedId = null; render(); });
      els.profileSelect.addEventListener('change', event => { state.profile = event.target.value; state.selectedId = null; render(); });
      els.physicalRange.addEventListener('input', event => {
        state.minPhysical = Number(event.target.value);
        els.physicalValue.textContent = state.minPhysical.toFixed(2);
        state.selectedId = null;
        render();
      });
      els.policyPhysicalRange.addEventListener('input', event => {
        state.policyPhysical = Number(event.target.value);
        state.policyPreset = 'custom';
        els.policyPhysicalValue.textContent = state.policyPhysical.toFixed(2);
        syncControls();
        render();
      });
      els.policyPfakeSelect.addEventListener('change', event => {
        state.policyPfake = Number(event.target.value);
        state.policyPreset = 'custom';
        syncControls();
        render();
      });
      els.policyMaxEv.addEventListener('input', event => {
        state.policyMaxEv = Number(event.target.value);
        state.policyPreset = 'custom';
        syncControls();
        render();
      });
      els.policyPresetSelect.addEventListener('change', event => {
        applyPolicyPreset(event.target.value);
        render();
      });
      els.sortSelect.addEventListener('change', event => { state.sort = event.target.value; render(); });
      document.getElementById('exportCsv').addEventListener('click', exportVisibleCsv);
      document.getElementById('exportJson').addEventListener('click', exportVisibleJson);
      document.getElementById('copyShareLink').addEventListener('click', copyShareLink);
      render();
    }

    function syncControls() {
      els.runSelect.value = state.run;
      els.campaignSelect.value = state.campaign;
      els.scenarioSelect.value = state.scenario;
      els.decisionSelect.value = state.decision;
      els.profileSelect.value = state.profile;
      els.physicalRange.value = String(state.minPhysical);
      els.physicalValue.textContent = state.minPhysical.toFixed(2);
      els.policyPresetSelect.value = state.policyPreset;
      els.policyPhysicalRange.value = String(state.policyPhysical);
      els.policyPhysicalValue.textContent = state.policyPhysical.toFixed(2);
      els.policyPfakeSelect.value = policyPfakeValue(state.policyPfake);
      els.policyMaxEv.value = String(state.policyMaxEv);
      els.sortSelect.value = state.sort;
    }

    function fillSelect(select, options) {
      select.innerHTML = options.map(([value, text]) => `<option value="${escapeAttr(value)}">${escapeHtml(text)}</option>`).join('');
    }

    function filteredEvents() {
      let rows = payload.events.filter(event => String(event.run_index) === state.run);
      if (state.campaign !== 'all') rows = rows.filter(event => event.campaign === state.campaign);
      if (state.scenario !== 'all') rows = rows.filter(event => event.scenario === state.scenario);
      if (state.decision !== 'all') rows = rows.filter(event => event.decision === state.decision);
      if (state.profile !== 'all') rows = rows.filter(event => event.platform_profile === state.profile);
      rows = rows.filter(event => event.physical_assurance >= state.minPhysical);
      rows.sort((a, b) => {
        if (state.sort === 'physical') return b.physical_assurance - a.physical_assurance;
        if (state.sort === 'margin') return b.auth_margin - a.auth_margin;
        if (state.sort === 'scenario') return a.scenario.localeCompare(b.scenario);
        return (b.attack_ev - a.attack_ev) || (a.physical_assurance - b.physical_assurance);
      });
      return rows;
    }

    function render() {
      const rows = filteredEvents();
      if (!rows.find(row => rowKey(row) === state.selectedId)) {
        state.selectedId = rows.length ? rowKey(rows[0]) : null;
      }
      renderCards(rows);
      renderDecisionChart(rows);
      renderBlockerChart(rows);
      renderPolicySensitivity(rows);
      renderRows(rows);
      const selected = rows.find(row => rowKey(row) === state.selectedId);
      renderDetail(selected);
      renderScenarioCompare(selected);
      renderCampaignMatrix();
      writeHashState();
    }

    function renderCards(rows) {
      const count = rows.length;
      const instant = rows.filter(row => row.decision === 'INSTANT_OK').length;
      const avgPhysical = average(rows, 'physical_assurance');
      const avgEv = average(rows, 'attack_ev');
      const unsafeInstant = rows.filter(isUnsafeInstant).length;
      const frictionProxy = rows.filter(isFrictionProxy).length;
      const policyPass = rows.filter(passesPolicy).length;
      els.eventsCount.textContent = count;
      els.eventsSub.textContent = `run ${state.run}`;
      els.instantRate.textContent = count ? `${Math.round(instant / count * 100)}%` : '0%';
      els.avgPhysical.textContent = avgPhysical.toFixed(2);
      els.avgEv.textContent = avgEv.toFixed(2);
      els.unsafeInstant.textContent = unsafeInstant;
      els.frictionProxy.textContent = frictionProxy;
      els.policyPassRate.textContent = count ? `${Math.round(policyPass / count * 100)}%` : '0%';
    }

    function renderDecisionChart(rows) {
      const counts = new Map();
      rows.forEach(row => counts.set(row.decision, (counts.get(row.decision) || 0) + 1));
      if (!rows.length) {
        els.chart.innerHTML = '<div class="empty">No events match the filters.</div>';
        return;
      }
      els.chart.innerHTML = [...counts.entries()].sort((a, b) => b[1] - a[1]).map(([decision, count]) => {
        const pct = count / rows.length * 100;
        return `
          <div class="bar-row">
            <div>${escapeHtml(labelDecision(decision))}</div>
            <div class="bar-track"><div class="bar-fill ${decisionClass(decision)}" style="width:${pct.toFixed(1)}%"></div></div>
            <div>${pct.toFixed(0)}%</div>
          </div>
        `;
      }).join('');
    }

    function renderBlockerChart(rows) {
      const blockers = [
        ['auth_margin', 'Auth margin'],
        ['physical', 'Physical gate'],
        ['p_fake', 'P_fake cap'],
        ['attack_ev', 'Attack EV cap']
      ].map(([key, label]) => {
        const count = rows.filter(row => policyBlockers(row).includes(key)).length;
        return { key, label, count };
      });
      const maxCount = Math.max(1, ...blockers.map(item => item.count));
      if (!rows.length) {
        els.blockerChart.innerHTML = '<div class="empty">No visible rows for blocker analysis.</div>';
        return;
      }
      els.blockerChart.innerHTML = blockers.map(item => {
        const pct = item.count / maxCount * 100;
        return `
          <div class="bar-row">
            <div>${escapeHtml(item.label)}</div>
            <div class="bar-track"><div class="bar-fill ${item.count ? 'warn' : ''}" style="width:${pct.toFixed(1)}%"></div></div>
            <div>${item.count}</div>
          </div>
        `;
      }).join('');
    }

    function renderPolicySensitivity(rows) {
      const configs = policyPresetConfigs();
      const labels = [
        ['permissive', 'Permissive'],
        ['balanced', 'Balanced'],
        ['strict', 'Strict'],
        ['venue', 'Venue gate'],
        ['research', 'Research hardline']
      ];
      if (!rows.length) {
        els.policySensitivityChart.innerHTML = '<div class="empty">No visible rows for policy sensitivity.</div>';
        return;
      }
      els.policySensitivityChart.innerHTML = labels.map(([key, label]) => {
        const pass = rows.filter(row => passesPolicyWithConfig(row, configs[key])).length;
        const pct = pass / rows.length * 100;
        return `
          <div class="bar-row">
            <div>${escapeHtml(label)}</div>
            <div class="bar-track"><div class="bar-fill ${key === state.policyPreset ? '' : 'warn'}" style="width:${pct.toFixed(1)}%"></div></div>
            <div>${pct.toFixed(0)}%</div>
          </div>
        `;
      }).join('');
    }

    function renderRows(rows) {
      els.rows.innerHTML = rows.map(row => `
        <tr class="${rowKey(row) === state.selectedId ? 'selected' : ''}" data-id="${escapeAttr(rowKey(row))}">
          <td>${escapeHtml(row.scenario)}</td>
          <td>${escapeHtml(campaignLabel(row.campaign))}</td>
          <td><span class="decision ${decisionClass(row.decision)}">${escapeHtml(labelDecision(row.decision))}</span></td>
          <td><span class="decision ${policyClass(row)}">${escapeHtml(policyLabel(row))}</span></td>
          <td>${escapeHtml(row.platform_profile)}</td>
          <td>${formatNumber(row.physical_assurance)}</td>
          <td>${formatSigned(row.auth_margin)}</td>
          <td>${formatNumber(row.attack_ev)}</td>
        </tr>
      `).join('');
      [...els.rows.querySelectorAll('tr')].forEach(tr => {
        tr.addEventListener('click', () => {
          state.selectedId = tr.dataset.id;
          render();
        });
      });
    }

    function renderCampaignMatrix() {
      const active = state.campaign;
      els.campaignRows.innerHTML = dynamicCampaignMetrics().map(row => `
        <tr class="${active === row.campaign ? 'selected' : ''}" data-campaign="${escapeAttr(row.campaign)}">
          <td>${escapeHtml(campaignLabel(row.campaign))}</td>
          <td>${row.events}</td>
          <td>${percent(row.instant_rate)}</td>
          <td>${percent(row.reject_rate)}</td>
          <td>${percent(row.unsafe_instant_rate)}</td>
          <td>${percent(row.friction_rate)}</td>
          <td>${percent(row.policy_pass_rate)}</td>
          <td>${percent(row.policy_blocked_rate)}</td>
          <td>${formatNumber(row.avg_physical)}</td>
          <td>${formatNumber(row.avg_attack_ev)}</td>
        </tr>
      `).join('');
      [...els.campaignRows.querySelectorAll('tr')].forEach(tr => {
        tr.addEventListener('click', () => {
          state.campaign = tr.dataset.campaign;
          state.selectedId = null;
          syncControls();
          render();
        });
      });
    }

    function renderScenarioCompare(selectedRow) {
      const scenario = state.scenario !== 'all'
        ? state.scenario
        : selectedRow
          ? selectedRow.scenario
          : payload.scenarios[0];
      els.scenarioCompareHint.textContent = scenario;
      const rows = payload.campaigns.map(campaign => {
        const series = payload.events.filter(row => row.campaign === campaign.name && row.scenario === scenario);
        const count = series.length;
        const instant = series.filter(row => row.decision === 'INSTANT_OK').length;
        const pass = series.filter(passesPolicy).length;
        const blocked = series.filter(row => row.decision === 'INSTANT_OK' && !passesPolicy(row)).length;
        const unsafe = series.filter(isUnsafeInstant).length;
        const worstEv = count ? Math.max(...series.map(row => row.attack_ev)) : 0;
        const minPhysical = count ? Math.min(...series.map(row => row.physical_assurance)) : 0;
        return {
          campaign: campaign.name,
          events: count,
          instant_rate: count ? instant / count : 0,
          policy_pass_rate: count ? pass / count : 0,
          blocked_instants: blocked,
          unsafe_instants: unsafe,
          avg_physical: average(series, 'physical_assurance'),
          min_physical: minPhysical,
          worst_ev: worstEv
        };
      });
      els.scenarioCompareRows.innerHTML = rows.map(row => `
        <tr class="${state.campaign === row.campaign ? 'selected' : ''}" data-campaign="${escapeAttr(row.campaign)}">
          <td>${escapeHtml(campaignLabel(row.campaign))}</td>
          <td>${row.events}</td>
          <td>${percent(row.instant_rate)}</td>
          <td>${percent(row.policy_pass_rate)}</td>
          <td>${row.blocked_instants}</td>
          <td>${formatNumber(row.avg_physical)}</td>
          <td>${formatNumber(row.worst_ev)}</td>
          <td>${escapeHtml(compareRiskNote(row))}</td>
        </tr>
      `).join('');
      [...els.scenarioCompareRows.querySelectorAll('tr')].forEach(tr => {
        tr.addEventListener('click', () => {
          state.campaign = tr.dataset.campaign;
          state.scenario = scenario;
          state.selectedId = null;
          syncControls();
          render();
        });
      });
    }

    function renderDetail(row) {
      if (!row) {
        els.detailRun.textContent = '';
        els.detail.innerHTML = '<div class="empty">No selected encounter.</div>';
        return;
      }
      els.detailRun.textContent = `run ${row.run_index}`;
      els.detail.innerHTML = `
        <div>
          <h4>${escapeHtml(row.scenario)}</h4>
          <div class="detail-meta">
            <span class="chip">${escapeHtml(row.region)}</span>
            <span class="chip">${escapeHtml(campaignLabel(row.campaign))}</span>
            <span class="chip">${escapeHtml(row.platform_profile)}</span>
            <span class="decision ${decisionClass(row.decision)}">${escapeHtml(labelDecision(row.decision))}</span>
            <span class="decision ${policyClass(row)}">${escapeHtml(policyLabel(row))}</span>
          </div>
        </div>
        <div class="metric-grid">
          ${metric('Auth / threshold', `${formatNumber(row.auth_score)} / ${formatNumber(row.threshold)}`)}
          ${metric('Physical assurance', formatNumber(row.physical_assurance))}
          ${metric('Relay resistance', formatNumber(row.relay_resistance))}
          ${metric('Cluster confidence', formatNumber(row.cluster_confidence))}
          ${metric('Platform reliability', formatNumber(row.platform_reliability))}
          ${metric('Effective witnesses', formatNumber(row.effective_witnesses))}
          ${metric('P fake', row.p_fake.toExponential(2))}
          ${metric('Attack EV', formatNumber(row.attack_ev))}
          ${metric('Policy outcome', policyLabel(row))}
        </div>
        <div class="chart">
          ${gauge('Relay', row.relay_resistance)}
          ${gauge('Cluster', row.cluster_confidence)}
          ${gauge('Platform', row.platform_reliability)}
          ${gauge('Context', row.context_score)}
        </div>
        <div class="metric-grid">
          ${metric('Synthetic observations', row.synthetic_observations)}
          ${metric('Vendor buckets', row.synthetic_vendor_buckets)}
          ${metric('RSSI spread', row.synthetic_rssi_spread)}
          ${metric('Max limit', `${formatNumber(row.max_limit)} V`)}
        </div>
        ${renderStability(row)}
        <ul class="notes">
          ${(row.notes.length ? row.notes : ['No risk notes for this filtered encounter.']).map(note => `<li>${escapeHtml(note)}</li>`).join('')}
        </ul>
      `;
    }

    function renderStability(row) {
      const series = scenarioSeries(row);
      const instant = series.filter(item => item.decision === 'INSTANT_OK').length;
      const pass = series.filter(passesPolicy).length;
      const blocked = series.filter(item => item.decision === 'INSTANT_OK' && !passesPolicy(item)).length;
      const minPhysical = Math.min(...series.map(item => item.physical_assurance));
      const worstEv = Math.max(...series.map(item => item.attack_ev));
      return `
        <div>
          <h4>Scenario Stability</h4>
          <div class="metric-grid">
            ${metric('Runs observed', series.length)}
            ${metric('Instant across runs', percent(instant / series.length))}
            ${metric('Policy pass across runs', percent(pass / series.length))}
            ${metric('Policy blocked instants', blocked)}
            ${metric('Minimum physical', formatNumber(minPhysical))}
            ${metric('Worst attack EV', formatNumber(worstEv))}
          </div>
        </div>
        <div class="timeline" aria-label="Scenario run timeline">
          ${series.map(item => `<span class="tick ${decisionClass(item.decision)} ${passesPolicy(item) ? '' : item.decision === 'INSTANT_OK' ? 'policy-blocked' : ''}" title="run ${item.run_index}: ${escapeAttr(labelDecision(item.decision))}, ${escapeAttr(policyLabel(item))}"></span>`).join('')}
        </div>
      `;
    }

    function scenarioSeries(row) {
      return payload.events
        .filter(item => item.campaign === row.campaign && item.scenario === row.scenario)
        .sort((a, b) => a.run_index - b.run_index);
    }

    function metric(label, value) {
      return `<div class="metric"><span>${escapeHtml(label)}</span><strong>${escapeHtml(String(value))}</strong></div>`;
    }

    function gauge(label, value) {
      return `
        <div class="bar-row">
          <div>${escapeHtml(label)}</div>
          <div class="bar-track"><div class="bar-fill ${value < 0.45 ? 'bad' : value < 0.6 ? 'warn' : ''}" style="width:${(value * 100).toFixed(1)}%"></div></div>
          <div>${formatNumber(value)}</div>
        </div>
      `;
    }

    function rowKey(row) {
      return `${row.run_index}|${row.campaign}|${row.scenario}`;
    }

    function dynamicCampaignMetrics() {
      return payload.campaigns.map(campaign => {
        const rows = payload.events.filter(row => row.campaign === campaign.name);
        const count = rows.length;
        const instant = rows.filter(row => row.decision === 'INSTANT_OK').length;
        const reject = rows.filter(row => row.decision === 'REJECT_OR_ESCROW').length;
        const unsafe = rows.filter(isUnsafeInstant).length;
        const friction = rows.filter(isFrictionProxy).length;
        const pass = rows.filter(passesPolicy).length;
        const blocked = rows.filter(row => row.decision === 'INSTANT_OK' && !passesPolicy(row)).length;
        return {
          campaign: campaign.name,
          events: count,
          instant_rate: count ? instant / count : 0,
          reject_rate: count ? reject / count : 0,
          unsafe_instant_rate: count ? unsafe / count : 0,
          friction_rate: count ? friction / count : 0,
          policy_pass_rate: count ? pass / count : 0,
          policy_blocked_rate: count ? blocked / count : 0,
          avg_physical: average(rows, 'physical_assurance'),
          avg_attack_ev: average(rows, 'attack_ev')
        };
      });
    }

    function isUnsafeInstant(row) {
      return row.decision === 'INSTANT_OK' && (row.attack_ev > 0 || row.p_fake > 0.0001);
    }

    function isFrictionProxy(row) {
      return row.decision !== 'INSTANT_OK' && row.auth_margin > 0 && row.physical_assurance >= 0.6 && row.attack_ev < 0;
    }

    function passesPolicy(row) {
      return passesPolicyWithConfig(row, {
        policyPhysical: state.policyPhysical,
        policyPfake: state.policyPfake,
        policyMaxEv: state.policyMaxEv
      });
    }

    function passesPolicyWithConfig(row, config) {
      return row.auth_margin >= 0
        && row.physical_assurance >= config.policyPhysical
        && row.p_fake <= config.policyPfake
        && row.attack_ev <= config.policyMaxEv;
    }

    function policyBlockers(row) {
      const blockers = [];
      if (row.auth_margin < 0) blockers.push('auth_margin');
      if (row.physical_assurance < state.policyPhysical) blockers.push('physical');
      if (row.p_fake > state.policyPfake) blockers.push('p_fake');
      if (row.attack_ev > state.policyMaxEv) blockers.push('attack_ev');
      return blockers;
    }

    function policyLabel(row) {
      if (passesPolicy(row)) return row.decision === 'INSTANT_OK' ? 'Policy pass' : 'Policy candidate';
      if (row.decision === 'INSTANT_OK') return 'Policy blocked';
      return 'Not eligible';
    }

    function policyClass(row) {
      if (passesPolicy(row)) return '';
      if (row.decision === 'INSTANT_OK') return 'pending';
      return 'limited';
    }

    function applyPolicyPreset(preset) {
      const presets = policyPresetConfigs();
      state.policyPreset = preset;
      if (presets[preset]) {
        Object.assign(state, presets[preset]);
      }
      syncControls();
    }

    function policyPresetConfigs() {
      return {
        permissive: { policyPhysical: 0.50, policyPfake: 0.01, policyMaxEv: 0 },
        balanced: { policyPhysical: 0.60, policyPfake: 0.0001, policyMaxEv: 0 },
        strict: { policyPhysical: 0.80, policyPfake: 0.000001, policyMaxEv: -50 },
        venue: { policyPhysical: 0.85, policyPfake: 0.000001, policyMaxEv: -25 },
        research: { policyPhysical: 0.95, policyPfake: 0.00000001, policyMaxEv: -100 }
      };
    }

    function campaignLabel(name) {
      const campaign = payload.campaigns.find(item => item.name === name);
      return campaign ? campaign.label : name;
    }

    function exportVisibleCsv() {
      const rows = filteredEvents();
      const headers = ['run_index','campaign','scenario','decision','policy_outcome','platform_profile','physical_assurance','auth_margin','attack_ev','p_fake'];
      const lines = [headers.join(',')];
      rows.forEach(row => {
        lines.push(headers.map(key => csvCell(key === 'policy_outcome' ? policyLabel(row) : row[key])).join(','));
      });
      downloadText(`shakecheck-visible-run-${state.run}.csv`, lines.join('\n'), 'text/csv;charset=utf-8');
    }

    function exportVisibleJson() {
      const rows = filteredEvents().map(row => ({
        ...row,
        policy_outcome: policyLabel(row),
        policy_blockers: policyBlockers(row)
      }));
      downloadText(
        `shakecheck-visible-run-${state.run}.json`,
        JSON.stringify({ state, rows }, null, 2),
        'application/json;charset=utf-8'
      );
    }

    async function copyShareLink() {
      writeHashState();
      const button = document.getElementById('copyShareLink');
      const url = location.href;
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(url);
        } else {
          const input = document.createElement('input');
          input.value = url;
          document.body.appendChild(input);
          input.select();
          document.execCommand('copy');
          input.remove();
        }
        flashButton(button, 'Copied');
      } catch (_error) {
        flashButton(button, 'Copy failed');
      }
    }

    function downloadText(filename, text, type) {
      const blob = new Blob([text], { type });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      link.click();
      URL.revokeObjectURL(url);
    }

    function flashButton(button, label) {
      const original = button.textContent;
      button.textContent = label;
      window.setTimeout(() => { button.textContent = original; }, 900);
    }

    function compareRiskNote(row) {
      if (!row.events) return 'No data';
      if (row.blocked_instants > 0) return 'Instant path needs stricter gate';
      if (row.unsafe_instants > 0) return 'Unsafe instant proxy present';
      if (row.min_physical < state.policyPhysical) return 'Physical floor is unstable';
      if (row.worst_ev > state.policyMaxEv) return 'Attack EV tail exceeds gate';
      return 'Stable under current policy';
    }

    function applyHashState() {
      if (!location.hash || location.hash.length < 2) return;
      const params = new URLSearchParams(location.hash.slice(1));
      for (const key of ['run', 'campaign', 'scenario', 'decision', 'profile', 'sort', 'policyPreset']) {
        if (params.has(key)) state[key] = params.get(key);
      }
      if (params.has('minPhysical')) {
        state.minPhysical = Math.max(0, Math.min(1, Number(params.get('minPhysical')) || 0));
      }
      if (params.has('policyPhysical')) {
        state.policyPhysical = Math.max(0, Math.min(1, Number(params.get('policyPhysical')) || 0.6));
      }
      if (params.has('policyPfake')) {
        state.policyPfake = Number(params.get('policyPfake')) || 0.0001;
      }
      if (params.has('policyMaxEv')) {
        state.policyMaxEv = Number(params.get('policyMaxEv')) || 0;
      }
    }

    function writeHashState() {
      const params = new URLSearchParams();
      for (const key of ['run', 'campaign', 'scenario', 'decision', 'profile', 'sort', 'policyPreset']) {
        params.set(key, state[key]);
      }
      params.set('minPhysical', state.minPhysical.toFixed(2));
      params.set('policyPhysical', state.policyPhysical.toFixed(2));
      params.set('policyPfake', policyPfakeValue(state.policyPfake));
      params.set('policyMaxEv', String(state.policyMaxEv));
      const next = `#${params.toString()}`;
      if (location.hash !== next) history.replaceState(null, '', next);
    }

    function csvCell(value) {
      const text = String(value ?? '');
      return `"${text.replaceAll('"', '""')}"`;
    }

    function average(rows, key) {
      return rows.length ? rows.reduce((sum, row) => sum + Number(row[key]), 0) / rows.length : 0;
    }

    function decisionClass(decision) {
      if (decision.includes('REJECT')) return 'reject';
      if (decision.includes('PENDING')) return 'pending';
      if (decision.includes('LIMITED') || decision.includes('GUARDED')) return 'limited';
      return '';
    }

    function labelDecision(decision) {
      return {
        INSTANT_OK: 'Instant OK',
        PENDING_OR_GUARDED: 'Pending / guarded',
        REJECT_OR_ESCROW: 'Reject / escrow',
        MINING_OK: 'Mining OK',
        MINING_LIMITED: 'Mining limited',
        RECOVERY_GUARDED: 'Recovery guarded',
        RECOVERY_REJECT: 'Recovery reject',
        SERVICE_OK: 'Service OK',
        SERVICE_LIMITED: 'Service limited'
      }[decision] || decision;
    }

    function formatNumber(value) {
      return Number(value).toFixed(2);
    }

    function formatSigned(value) {
      const n = Number(value);
      return `${n >= 0 ? '+' : ''}${n.toFixed(2)}`;
    }

    function percent(value) {
      return `${Math.round(Number(value) * 100)}%`;
    }

    function policyPfakeValue(value) {
      const n = Number(value);
      if (n <= 0.00000001) return '0.00000001';
      if (n <= 0.000001) return '0.000001';
      if (n <= 0.0001) return '0.0001';
      return '0.01';
    }

    function escapeHtml(value) {
      return String(value)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#039;');
    }

    function escapeAttr(value) {
      return escapeHtml(value);
    }

    init();
  </script>
</body>
</html>
"""
