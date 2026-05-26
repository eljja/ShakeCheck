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
```

Operational constraints:

- Prefer local network operation during pilot tests.
- Publish only manifests, commitments, nullifiers, and aggregate calibration metrics.
- Never publish raw wireless identifiers or exact location traces.
