"""Command-line entry point for ShakeCheck simulations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from shakecheck_sdk import ActionPurpose, DeviceBinding, LocalContextSummary, SDKDevice, ShakeIntent, create_proof_receipt

from .local_proof import Device, LocalContext, create_shake_receipt, verify_shake_receipt
from .privacy import PrivacyPolicy
from .reporting import render_report
from .scenarios import SCENARIOS
from .simulator import simulate_many
from .calibration import render_calibration_report
from .monte_carlo import render_monte_carlo_report
from .longrun import run_resumable_simulation


def cmd_simulate(args: argparse.Namespace) -> int:
    results = simulate_many(SCENARIOS, seed=args.seed)
    report = render_report(results, seed=args.seed)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_local_proof(args: argparse.Namespace) -> int:
    sender = Device("sender-phone", "cluster-a", trust_score=0.8)
    receiver = Device("receiver-phone", "cluster-b", trust_score=0.7)
    witnesses = [
        Device("witness-1", "cluster-c"),
        Device("witness-2", "cluster-d"),
        Device("witness-3", "cluster-e"),
    ]
    context = LocalContext(
        coarse_cell="seoul-11",
        time_bucket="2026-05-07T07",
        rf_entropy_bucket=5,
        location_consistency=0.91,
        k_anonymity=80,
    )
    receipt = create_shake_receipt(
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=context,
        purpose="payment",
        epoch="2026-05-07",
        amount=args.amount,
    )
    verification = verify_shake_receipt(
        receipt=receipt,
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=context,
        amount=args.amount,
        policy=PrivacyPolicy(),
    )
    payload = {
        "accepted": verification.accepted,
        "score": round(verification.score, 4),
        "effective_witnesses": round(verification.effective_witnesses, 4),
        "reasons": verification.reasons,
        "public_receipt": {
            **receipt.public_fields(),
            "witness_count": len(receipt.witnesses),
            "witness_nullifiers": [w.witness_nullifier for w in receipt.witnesses],
        },
        "privacy_note": "raw location, raw RF, social graph, and stable device IDs are not included",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_sdk_proof(args: argparse.Namespace) -> int:
    sender = SDKDevice(DeviceBinding("sender-phone", "cluster-a", 0.9), secret=b"s" * 32)
    receiver = SDKDevice(DeviceBinding("receiver-phone", "cluster-b", 0.85), secret=b"r" * 32)
    witnesses = (
        SDKDevice(DeviceBinding("witness-1", "cluster-c", 0.7), secret=b"1" * 32),
        SDKDevice(DeviceBinding("witness-2", "cluster-d", 0.7), secret=b"2" * 32),
        SDKDevice(DeviceBinding("witness-3", "cluster-e", 0.7), secret=b"3" * 32),
    )
    receipt = create_proof_receipt(
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=LocalContextSummary(
            coarse_cell="seoul-11",
            time_bucket="2026-05-10T10",
            rf_entropy_bucket=5,
            location_consistency=0.92,
            k_anonymity=args.k_anonymity,
        ),
        intent=ShakeIntent(
            purpose=ActionPurpose.PAYMENT,
            amount=args.amount,
            risk=args.risk,
            epoch="2026-05-10",
        ),
    )
    print(json.dumps(receipt.public_payload(), ensure_ascii=False, indent=2))
    return 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    report = render_calibration_report()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_monte_carlo(args: argparse.Namespace) -> int:
    report = render_monte_carlo_report(runs=args.runs, seed=args.seed)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_long_run(args: argparse.Namespace) -> int:
    checkpoint = run_resumable_simulation(
        total_runs=args.runs,
        seed=args.seed,
        state_dir=Path(args.state_dir),
        report_every=args.report_every,
        stop_after=args.stop_after,
    )
    print(
        json.dumps(
            {
                "state_dir": args.state_dir,
                "completed_runs": checkpoint["completed_runs"],
                "total_runs": checkpoint["total_runs"],
                "progress_html": str(Path(args.state_dir) / "progress.html"),
                "events": str(Path(args.state_dir) / "events.jsonl"),
                "checkpoint": str(Path(args.state_dir) / "checkpoint.json"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shakecheck")
    sub = parser.add_subparsers(dest="command", required=True)

    sim = sub.add_parser("simulate", help="run scenario simulator and write markdown report")
    sim.add_argument("--seed", type=int, default=42)
    sim.add_argument("--out", default="reports/simulation-report-ko.md")
    sim.set_defaults(func=cmd_simulate)

    proof = sub.add_parser("local-proof", help="run local proof prototype demo")
    proof.add_argument("--amount", type=float, default=12.0)
    proof.set_defaults(func=cmd_local_proof)

    sdk_proof = sub.add_parser("sdk-proof", help="run SDK proof decision demo")
    sdk_proof.add_argument("--amount", type=float, default=12.0)
    sdk_proof.add_argument("--risk", type=float, default=0.1)
    sdk_proof.add_argument("--k-anonymity", type=int, default=80)
    sdk_proof.set_defaults(func=cmd_sdk_proof)

    calibrate = sub.add_parser("calibrate", help="write calibration/sensitivity report")
    calibrate.add_argument("--out", default="reports/calibration-report.md")
    calibrate.set_defaults(func=cmd_calibrate)

    monte = sub.add_parser("monte-carlo", help="write Monte Carlo robustness report")
    monte.add_argument("--runs", type=int, default=200)
    monte.add_argument("--seed", type=int, default=1000)
    monte.add_argument("--out", default="reports/monte-carlo-report.md")
    monte.set_defaults(func=cmd_monte_carlo)

    long_run = sub.add_parser("long-run", help="run resumable long simulation with HTML progress")
    long_run.add_argument("--runs", type=int, default=1000)
    long_run.add_argument("--seed", type=int, default=1000)
    long_run.add_argument("--state-dir", default="reports/long-run")
    long_run.add_argument("--report-every", type=int, default=25)
    long_run.add_argument("--stop-after", type=int, default=None)
    long_run.set_defaults(func=cmd_long_run)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
