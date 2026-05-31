# ShakeCheck macOS Stationary Server

macOS stationary app target.

Primary roles:

- Personal PC Vault and recovery guard.
- Stationary witness for home, office, venue, and campus pilots.
- Settlement relay for delayed e-Checks.
- Sensor calibration collector for Apple handheld devices.

Prototype command:

```bash
python -m shakecheck_stationary.cli status --platform macos --node-id macos-stationary-dev
python -m shakecheck_stationary.cli pairing-code --platform macos --node-id macos-stationary-dev --ttl-seconds 600
python -m shakecheck_stationary.cli serve --platform macos --node-id macos-stationary-dev --port 8765 --ingest-token local-pairing-token-123 --rate-limit-per-minute 60
```

Local pilot API:

- `GET /status`
- `POST /ingest/receipt`
- `POST /ingest/echeck`
- `POST /ingest/calibration`

POST ingest requests require `X-ShakeCheck-Token`.
Rate-limited requests return `429`; handheld clients should back off and retry later.

Security rules:

- Use explicit local approval for high-value co-sign.
- Keep raw sensor traces local.
- Use coarse environment groups for calibration reporting.
- Disable public relay behavior by default until local testnet policy is stable.
