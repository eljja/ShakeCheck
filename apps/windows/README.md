# ShakeCheck Windows Stationary Server

Windows stationary app target.

Primary roles:

- PC Vault for high-value co-sign.
- Stationary witness for nearby handheld proof.
- Local settlement relay for pending receipts and e-Checks.
- Sensor calibration collector for Android/Apple CSV logs.

Prototype command:

```powershell
python -m shakecheck_stationary.cli status --platform windows --node-id windows-stationary-dev
python -m shakecheck_stationary.cli pairing-code --platform windows --node-id windows-stationary-dev --ttl-seconds 600
python -m shakecheck_stationary.cli serve --platform windows --node-id windows-stationary-dev --port 8765 --ingest-token local-pairing-token-123 --rate-limit-per-minute 60
```

Local pilot API:

- `GET /status`
- `POST /ingest/receipt`
- `POST /ingest/echeck`
- `POST /ingest/calibration`

POST ingest requests require `X-ShakeCheck-Token`.
Rate-limited requests return `429`; handheld clients should back off and retry later.

Security rules:

- Keep vault approval explicit and user-controlled.
- Do not auto-guarantee other users' value.
- Do not store raw GPS traces, raw Bluetooth identifiers, or social graph data.
- Treat handheld proof as pending unless physical assurance and witness diversity are sufficient.
