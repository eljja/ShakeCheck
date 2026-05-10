# ShakeCheck Desktop App

Desktop app provides PC Vault and stationary service node modes.

Initial milestones:

1. CLI vault policy prototype. Done in `shakecheck_vault`.
2. Mobile pairing and high-value co-sign request.
3. Recovery delay and emergency freeze.
4. Stationary service node health monitor.
5. Receipt verification and batch relay.

Candidate stack: Tauri + Rust core after the Python SDK contract stabilizes.

Prototype command:

```powershell
python -m shakecheck_vault.cli cosign --amount 250
python -m shakecheck_vault.cli cosign --amount 250 --confirmed
python -m shakecheck_vault.cli pair --confirmed
python -m shakecheck_vault.cli registry --path reports/vault-registry-demo.json
```
