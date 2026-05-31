"""Small stdlib HTTP server for stationary ShakeCheck pilots."""

from __future__ import annotations

import json
import hmac
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .server import StationaryServerConfig, StationaryServerState
from .storage import IngestKind, IngestRecord, StationaryStore

MAX_BODY_BYTES = 128 * 1024
AUTH_HEADER = "X-ShakeCheck-Token"


class StationaryHttpServer(ThreadingHTTPServer):
    def __init__(self, config: StationaryServerConfig):
        config.validate()
        self.config = config
        self.store = StationaryStore(Path(config.storage_dir))
        self.rate_limiter = RateLimiter(limit_per_minute=config.rate_limit_per_minute)
        super().__init__((config.listen_host, config.listen_port), StationaryRequestHandler)


class StationaryRequestHandler(BaseHTTPRequestHandler):
    server: StationaryHttpServer

    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/status":
            self._write_json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        status = StationaryServerState(config=self.server.config).public_status()
        self._write_json(HTTPStatus.OK, status)

    def do_POST(self) -> None:  # noqa: N802
        kind = _kind_for_path(self.path)
        if kind is None:
            self._write_json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        if not self._authorized():
            self._write_json(HTTPStatus.UNAUTHORIZED, {"accepted": False, "error": "missing_or_invalid_pairing_token"})
            return
        if not self.server.rate_limiter.allow(self._rate_limit_key()):
            self._write_json(HTTPStatus.TOO_MANY_REQUESTS, {"accepted": False, "error": "rate_limited"})
            return
        try:
            payload = self._read_json_body()
            result = self.server.store.append(IngestRecord(kind=kind, payload=payload))
        except ValueError as exc:
            self._write_json(HTTPStatus.BAD_REQUEST, {"accepted": False, "error": str(exc)})
            return
        self._write_json(HTTPStatus.ACCEPTED, result)

    def log_message(self, format: str, *args: object) -> None:
        return

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            raise ValueError("empty request body")
        if length > MAX_BODY_BYTES:
            raise ValueError("request body too large")
        raw = self.rfile.read(length)
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("invalid JSON body") from exc
        if not isinstance(decoded, dict):
            raise ValueError("JSON body must be an object")
        return decoded

    def _write_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        self.send_response(status.value)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        expected = self.server.config.ingest_token
        if expected is None:
            return True
        supplied = self.headers.get(AUTH_HEADER)
        if supplied is None:
            return False
        return hmac.compare_digest(supplied, expected)

    def _rate_limit_key(self) -> str:
        token = self.headers.get(AUTH_HEADER) or "anonymous"
        client = self.client_address[0] if self.client_address else "unknown"
        return f"{client}:{token}"


def build_http_server(config: StationaryServerConfig) -> StationaryHttpServer:
    return StationaryHttpServer(config)


class RateLimiter:
    def __init__(self, *, limit_per_minute: int) -> None:
        self.limit_per_minute = limit_per_minute
        self._buckets: dict[str, tuple[int, int]] = {}

    def allow(self, key: str) -> bool:
        now_bucket = int(time.time() // 60)
        bucket, count = self._buckets.get(key, (now_bucket, 0))
        if bucket != now_bucket:
            bucket = now_bucket
            count = 0
        if count >= self.limit_per_minute:
            self._buckets[key] = (bucket, count)
            return False
        self._buckets[key] = (bucket, count + 1)
        return True


def _kind_for_path(path: str) -> IngestKind | None:
    return {
        "/ingest/receipt": "receipt",
        "/ingest/echeck": "echeck",
        "/ingest/calibration": "calibration",
        "/ingest/challenge": "challenge",
    }.get(path)
