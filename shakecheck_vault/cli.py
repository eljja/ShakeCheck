"""CLI demo for the PC Vault prototype."""

from __future__ import annotations

import argparse
import json

from shakecheck_sdk import ActionPurpose, DeviceBinding, LocalContextSummary, SDKDevice, ShakeIntent, create_proof_receipt

from .policy import VaultAction, VaultPolicy, VaultRequest, evaluate_vault_request


def build_demo_receipt(amount: float, risk: float):
    sender = SDKDevice(DeviceBinding("sender-phone", "cluster-a", 0.9), secret=b"s" * 32)
    receiver = SDKDevice(DeviceBinding("receiver-phone", "cluster-b", 0.85), secret=b"r" * 32)
    witnesses = (
        SDKDevice(DeviceBinding("witness-1", "cluster-c", 0.7), secret=b"1" * 32),
        SDKDevice(DeviceBinding("witness-2", "cluster-d", 0.7), secret=b"2" * 32),
        SDKDevice(DeviceBinding("witness-3", "cluster-e", 0.7), secret=b"3" * 32),
    )
    return create_proof_receipt(
        sender=sender,
        receiver=receiver,
        witnesses=witnesses,
        context=LocalContextSummary("cell:37.56:126.97", "t:100", 5, 0.92, 80),
        intent=ShakeIntent(ActionPurpose.PAYMENT, amount, risk, "2026-05-10"),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="shakecheck-vault")
    parser.add_argument("--amount", type=float, default=250.0)
    parser.add_argument("--risk", type=float, default=0.2)
    parser.add_argument("--confirmed", action="store_true")
    parser.add_argument("--frozen", action="store_true")
    args = parser.parse_args(argv)

    receipt = build_demo_receipt(args.amount, args.risk)
    decision = evaluate_vault_request(
        request=VaultRequest(
            action=VaultAction.COSIGN_PAYMENT,
            amount=args.amount,
            created_at_seconds=1_768_000_000,
            user_confirmed=args.confirmed,
            receipt=receipt,
        ),
        policy=VaultPolicy(frozen=args.frozen),
    )
    payload = {
        "vault_status": decision.status.value,
        "request_id": decision.request_id,
        "effective_after_seconds": decision.effective_after_seconds,
        "reasons": decision.reasons,
        "sdk_decision": receipt.public_payload()["decision"],
        "sdk_finality": receipt.public_payload()["finality"],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

