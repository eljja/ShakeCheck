"""CLI for stationary ShakeCheck server prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .http_server import build_http_server
from .pairing import create_pairing_payload
from .server import StationaryServerConfig, StationaryServerState
from .storage import IngestRecord, StationaryStore


def cmd_status(args: argparse.Namespace) -> int:
    config = StationaryServerConfig(
        platform=args.platform,
        node_id=args.node_id,
        listen_host=args.host,
        listen_port=args.port,
        storage_dir=args.storage_dir,
        ingest_token=args.ingest_token,
        rate_limit_per_minute=args.rate_limit_per_minute,
    )
    state = StationaryServerState(config=config)
    print(json.dumps(state.public_status(), ensure_ascii=False, indent=2))
    return 0


def cmd_ingest(args: argparse.Namespace) -> int:
    store = StationaryStore(Path(args.storage_dir))
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = store.append(IngestRecord(kind=args.kind, payload=payload))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    config = StationaryServerConfig(
        platform=args.platform,
        node_id=args.node_id,
        listen_host=args.host,
        listen_port=args.port,
        storage_dir=args.storage_dir,
        ingest_token=args.ingest_token,
        rate_limit_per_minute=args.rate_limit_per_minute,
    )
    server = build_http_server(config)
    print(f"ShakeCheck stationary server listening on http://{args.host}:{args.port}")
    server.serve_forever()
    return 0


def cmd_pairing_code(args: argparse.Namespace) -> int:
    base_url = f"http://{args.host}:{args.port}"
    payload = create_pairing_payload(node_id=args.node_id, base_url=base_url, ttl_seconds=args.ttl_seconds)
    print(
        json.dumps(
            {
                "pairing": payload.to_dict(),
                "deeplink": payload.to_deeplink(),
                "serve_command_hint": (
                    "python -m shakecheck_stationary.cli serve "
                    f"--platform {args.platform} --node-id {args.node_id} --host {args.host} --port {args.port} "
                    f"--ingest-token {payload.ingest_token}"
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shakecheck-stationary")
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="print stationary server public status")
    status.add_argument("--platform", choices=("windows", "linux", "macos"), required=True)
    status.add_argument("--node-id", default="stationary-dev")
    status.add_argument("--host", default="127.0.0.1")
    status.add_argument("--port", type=int, default=8765)
    status.add_argument("--storage-dir", default="reports/stationary-store")
    status.add_argument("--ingest-token", default=None)
    status.add_argument("--rate-limit-per-minute", type=int, default=60)
    status.set_defaults(func=cmd_status)

    ingest = sub.add_parser("ingest", help="append a privacy-safe JSON payload to local stationary storage")
    ingest.add_argument("--kind", choices=("receipt", "echeck", "calibration"), required=True)
    ingest.add_argument("--input", required=True)
    ingest.add_argument("--storage-dir", default="reports/stationary-store")
    ingest.set_defaults(func=cmd_ingest)

    serve = sub.add_parser("serve", help="run local stationary HTTP server")
    serve.add_argument("--platform", choices=("windows", "linux", "macos"), required=True)
    serve.add_argument("--node-id", default="stationary-dev")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument("--storage-dir", default="reports/stationary-store")
    serve.add_argument("--ingest-token", required=True, help="pairing token required for POST ingest endpoints")
    serve.add_argument("--rate-limit-per-minute", type=int, default=60)
    serve.set_defaults(func=cmd_serve)

    pairing = sub.add_parser("pairing-code", help="print handheld pairing payload/deeplink")
    pairing.add_argument("--platform", choices=("windows", "linux", "macos"), required=True)
    pairing.add_argument("--node-id", default="stationary-dev")
    pairing.add_argument("--host", default="127.0.0.1")
    pairing.add_argument("--port", type=int, default=8765)
    pairing.add_argument("--ttl-seconds", type=int, default=600)
    pairing.set_defaults(func=cmd_pairing_code)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
