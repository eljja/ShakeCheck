from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from shakecheck_stationary import IngestRecord, StationaryStore
from shakecheck_stationary.http_server import build_http_server
from shakecheck_stationary.server import StationaryServerConfig


class StationaryIngestTests(unittest.TestCase):
    def test_store_accepts_privacy_safe_payload_and_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = StationaryStore(Path(tmp))
            result = store.append(
                IngestRecord(
                    kind="receipt",
                    payload={
                        "event_id": "evt-1",
                        "nullifier": "n1",
                        "context_commitment": "c1",
                        "score_bucket": "high",
                    },
                )
            )

            self.assertTrue(result["accepted"])
            self.assertEqual(store.count("receipt"), 1)

    def test_store_rejects_raw_identifiers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = StationaryStore(Path(tmp))

            with self.assertRaises(ValueError):
                store.append(IngestRecord(kind="receipt", payload={"raw_gps": "37.0,127.0"}))

    def test_http_status_and_ingest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = StationaryServerConfig(
                platform="linux",
                node_id="linux-test",
                listen_host="127.0.0.1",
                listen_port=0,
                storage_dir=tmp,
                ingest_token="test-token-12345",
            )
            server = build_http_server(config)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            host, port = server.server_address
            base = f"http://{host}:{port}"
            try:
                ingest_payload = json.dumps({"event_id": "evt-1", "nullifier": "n1"}).encode("utf-8")
                request = urllib.request.Request(
                    f"{base}/ingest/receipt",
                    data=ingest_payload,
                    headers={"Content-Type": "application/json", "X-ShakeCheck-Token": "test-token-12345"},
                    method="POST",
                )
                with urllib.request.urlopen(request, timeout=5) as response:
                    accepted = json.loads(response.read().decode("utf-8"))
                with urllib.request.urlopen(f"{base}/status", timeout=5) as response:
                    status = json.loads(response.read().decode("utf-8"))
            finally:
                server.shutdown()
                server.server_close()

            self.assertTrue(accepted["accepted"])
            self.assertEqual(status["pending_receipts"], 1)

    def test_http_rejects_privacy_unsafe_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = StationaryServerConfig(
                platform="linux",
                node_id="linux-test",
                listen_host="127.0.0.1",
                listen_port=0,
                storage_dir=tmp,
                ingest_token="test-token-12345",
            )
            server = build_http_server(config)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            host, port = server.server_address
            try:
                request = urllib.request.Request(
                    f"http://{host}:{port}/ingest/receipt",
                    data=json.dumps({"ble_mac": "aa:bb"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "X-ShakeCheck-Token": "test-token-12345"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(request, timeout=5)
            finally:
                server.shutdown()
                server.server_close()

            self.assertEqual(error.exception.code, 400)

    def test_http_rejects_missing_pairing_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = StationaryServerConfig(
                platform="linux",
                node_id="linux-test",
                listen_host="127.0.0.1",
                listen_port=0,
                storage_dir=tmp,
                ingest_token="test-token-12345",
            )
            server = build_http_server(config)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            host, port = server.server_address
            try:
                request = urllib.request.Request(
                    f"http://{host}:{port}/ingest/receipt",
                    data=json.dumps({"event_id": "evt-1"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(request, timeout=5)
            finally:
                server.shutdown()
                server.server_close()

            self.assertEqual(error.exception.code, 401)

    def test_status_reports_auth_required_without_revealing_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = StationaryServerConfig(
                platform="linux",
                node_id="linux-test",
                listen_host="127.0.0.1",
                listen_port=0,
                storage_dir=tmp,
                ingest_token="test-token-12345",
            )
            server = build_http_server(config)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            host, port = server.server_address
            try:
                with urllib.request.urlopen(f"http://{host}:{port}/status", timeout=5) as response:
                    status = json.loads(response.read().decode("utf-8"))
            finally:
                server.shutdown()
                server.server_close()

            encoded = json.dumps(status)
            self.assertTrue(status["auth_required"])
            self.assertNotIn("test-token-12345", encoded)


if __name__ == "__main__":
    unittest.main()
