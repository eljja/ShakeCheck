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
```

Security rules:

- Use explicit local approval for high-value co-sign.
- Keep raw sensor traces local.
- Use coarse environment groups for calibration reporting.
- Disable public relay behavior by default until local testnet policy is stable.
