"""CLI demo for the PC Vault prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from shakecheck_sdk import ActionPurpose, DeviceBinding, LocalContextSummary, SDKDevice, ShakeIntent, create_proof_receipt

from .pairing import VaultPairingSession, evaluate_pairing_response
from .policy import VaultAction, VaultPolicy, VaultRequest, evaluate_vault_request
from .registry import RegisteredDevice, VaultRegistry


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
    sub = parser.add_subparsers(dest="command")

    cosign = sub.add_parser("cosign", help="demo vault co-sign decision")
    cosign.add_argument("--amount", type=float, default=250.0)
    cosign.add_argument("--risk", type=float, default=0.2)
    cosign.add_argument("--confirmed", action="store_true")
    cosign.add_argument("--frozen", action="store_true")

    pair = sub.add_parser("pair", help="demo mobile device pairing")
    pair.add_argument("--confirmed", action="store_true")
    pair.add_argument("--expired", action="store_true")
    pair.add_argument("--frozen", action="store_true")

    registry = sub.add_parser("registry", help="demo local device registry")
    registry.add_argument("--path", default="reports/vault-registry-demo.json")
    registry.add_argument("--activate", action="store_true")
    registry.add_argument("--revoke", default=None)
    args = parser.parse_args(argv)

    if args.command == "pair":
        return _cmd_pair(args)
    if args.command == "registry":
        return _cmd_registry(args)
    return _cmd_cosign(args)


def _cmd_cosign(args: argparse.Namespace) -> int:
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


def _cmd_pair(args: argparse.Namespace) -> int:
    session = VaultPairingSession(vault_secret=b"v" * 32)
    device_secret = b"d" * 32
    challenge = session.create_challenge(now_seconds=1_768_000_000)
    response = session.sign_device_response(
        challenge=challenge,
        binding=DeviceBinding("new-phone", "cluster-a", 0.35),
        device_secret=device_secret,
        user_confirmed=args.confirmed,
    )
    now = challenge.expires_at_seconds + 1 if args.expired else challenge.created_at_seconds + 30
    result = evaluate_pairing_response(
        challenge=challenge,
        response=response,
        device_secret=device_secret,
        now_seconds=now,
        policy=VaultPolicy(frozen=args.frozen),
    )
    payload = {
        "pairing_status": result.decision.status.value,
        "challenge_id": challenge.challenge_id,
        "effective_after_seconds": result.decision.effective_after_seconds,
        "device_label": result.device_binding.device_label if result.device_binding else None,
        "reasons": result.decision.reasons,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _cmd_registry(args: argparse.Namespace) -> int:
    registry = VaultRegistry(Path(args.path))
    now = 1_768_000_000
    if args.revoke:
        record = registry.revoke(device_id=args.revoke, now_seconds=now)
        payload = {"revoked": record.device_id, "status": record.status}
    elif args.activate:
        activated = registry.activate_due(now_seconds=now + 604_801)
        payload = {
            "activated": [record.device_id for record in activated],
            "devices": [_record_payload(record) for record in registry.list_devices()],
        }
    else:
        existing = [record for record in registry.list_devices() if record.device_id == "device-demo-1"]
        record = existing[0] if existing else registry.add_pending(
            device_id="device-demo-1",
            binding=DeviceBinding("new-phone", "cluster-a", 0.35),
            paired_at_seconds=now,
            active_after_seconds=now + 604_800,
        )
        payload = {
            "added": _record_payload(record),
            "devices": [_record_payload(record) for record in registry.list_devices()],
        }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _record_payload(record: RegisteredDevice) -> dict[str, object]:
    return {
        "device_id": record.device_id,
        "device_label": record.binding.device_label,
        "status": record.status,
        "active_after_seconds": record.active_after_seconds,
        "revoked": record.binding.revoked,
    }


if __name__ == "__main__":
    raise SystemExit(main())
