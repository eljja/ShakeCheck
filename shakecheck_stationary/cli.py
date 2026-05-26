"""CLI for stationary ShakeCheck server prototype."""

from __future__ import annotations

import argparse
import json

from .server import StationaryServerConfig, StationaryServerState


def cmd_status(args: argparse.Namespace) -> int:
    config = StationaryServerConfig(
        platform=args.platform,
        node_id=args.node_id,
        listen_host=args.host,
        listen_port=args.port,
    )
    state = StationaryServerState(config=config)
    print(json.dumps(state.public_status(), ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shakecheck-stationary")
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="print stationary server public status")
    status.add_argument("--platform", choices=("windows", "linux", "macos"), required=True)
    status.add_argument("--node-id", default="stationary-dev")
    status.add_argument("--host", default="127.0.0.1")
    status.add_argument("--port", type=int, default=8765)
    status.set_defaults(func=cmd_status)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
