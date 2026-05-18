# ShakeCheck

ShakeCheck 가능성 검증을 위한 실행형 prototype이다.

포함 범위:

- 지역 밀도, witness, 공모, 신규성, 한도, 공격 기대값 시뮬레이터
- privacy-preserving local proof prototype
- app-facing SDK model/state machine prototype
- rotating pseudonym, purpose-bound commitment, nullifier 모델
- 16개 기본 시나리오 검증
- 시스템 장기 수수료/채굴 유지 예시 보고서

실행:

```powershell
python -m shakecheck_sim.cli simulate --seed 42 --out reports/simulation-report-ko.md
python -m shakecheck_sim.cli calibrate --out reports/calibration-report.md
python -m shakecheck_sim.cli monte-carlo --runs 200 --out reports/monte-carlo-report.md
python -m shakecheck_sim.cli long-run --runs 1000 --state-dir reports/long-run
python -m shakecheck_sim.cli local-proof --amount 12
python -m shakecheck_sim.cli sdk-proof --amount 12 --risk 0.1
python -m shakecheck_vault.cli cosign --amount 250
python -m shakecheck_vault.cli pair --confirmed
python -m shakecheck_vault.cli registry --path reports/vault-registry-demo.json
python -m unittest discover -s tests
```

구조:

- `shakecheck_sdk/`: 앱들이 공유할 SDK model/state machine
- `shakecheck_sdk/decision.py`: 앱 표시용 즉시/보류/거절/risk decision
- `shakecheck_sdk/context.py`: raw sensor를 privacy-safe context summary로 변환
- `shakecheck_sim/`: 가능성 검증 simulator와 local proof prototype
- `apps/android/`: Android 앱 계획과 초기 스캐폴드
- `apps/ios/`: iOS 앱 계획과 초기 스캐폴드
- `apps/desktop/`: PC Vault/stationary node 앱 계획과 초기 스캐폴드
- `shakecheck_vault/`: PC Vault policy/CLI prototype
- `apps/windows-mobile/`: Windows tablet/handheld 앱 계획과 초기 스캐폴드
- `docs/`: 개발 계획과 platform 계약

주의:

- 현재 로컬 proof의 서명은 Python 표준 라이브러리만 쓰기 위한 HMAC 기반 모델이다.
- 실제 제품에서는 ML-DSA/ML-KEM 또는 hybrid PQ crypto, OS별 BLE/Wi-Fi/UWB API, secure enclave/keychain 연동이 필요하다.
- 이 prototype의 목적은 mainnet 구현이 아니라 파라미터와 공격 모델을 빠르게 검증하는 것이다.
