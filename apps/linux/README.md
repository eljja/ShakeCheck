# ShakeCheck Linux Stationary Server

Linux stationary app target.

Primary roles:

- Always-on stationary witness for community spaces, labs, and local testnets.
- Batch relay for pending receipts.
- Sensor calibration collector.
- Operator dashboard for proof health and worst-environment risk.

Prototype command:

```bash
python -m shakecheck_stationary.cli status --platform linux --node-id linux-stationary-dev
python -m shakecheck_stationary.cli pairing-code --platform linux --node-id linux-stationary-dev --ttl-seconds 600
python -m shakecheck_stationary.cli serve --platform linux --node-id linux-stationary-dev --port 8765 --ingest-token local-pairing-token-123 --rate-limit-per-minute 60
```

Local pilot API:

- `GET /status`
- `POST /ingest/receipt`
- `POST /ingest/echeck`
- `POST /ingest/calibration`

POST ingest requests require `X-ShakeCheck-Token`.
Rate-limited requests return `429`; handheld clients should back off and retry later.

Operational constraints:

- Prefer local network operation during pilot tests.
- Publish only manifests, commitments, nullifiers, and aggregate calibration metrics.
- Never publish raw wireless identifiers or exact location traces.
