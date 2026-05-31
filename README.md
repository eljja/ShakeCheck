# ShakeCheck

ShakeCheck 가능성 검증을 위한 실행형 prototype이다.

포함 범위:

- 지역 밀도, witness, 공모, 신규성, 한도, 공격 기대값 시뮬레이터
- privacy-preserving local proof prototype
- app-facing SDK model/state machine prototype
- shared app/network protocol contract for handheld and stationary apps
- rotating pseudonym, purpose-bound commitment, nullifier 모델
- relay/person-cluster/platform 신뢰도 기반 PhysicalAssurance gate
- Android/iOS/background/fallback/stationary synthetic observation simulator
- relay-heavy/cluster-farm/background-only/low-density/ticket/logistics synthetic campaigns
- 16개 기본 시나리오 검증
- 시스템 장기 수수료/채굴 유지 예시 보고서
- Android/Apple handheld app scaffolds for blind treasure, witness, wallet, local relay
- Windows/Linux/macOS stationary server scaffolds for PC Vault, witness, relay, calibration collector

실행:

```powershell
python -m shakecheck_sim.cli simulate --seed 42 --out reports/simulation-report-ko.md
python -m shakecheck_sim.cli calibrate --out reports/calibration-report.md
python -m shakecheck_sim.cli monte-carlo --runs 200 --out reports/monte-carlo-report.md
python -m shakecheck_sim.cli gui --runs 80 --out reports/simulator-gui.html
python -m shakecheck_sim.cli long-run --runs 1000 --state-dir reports/long-run
python -m shakecheck_sim.cli local-proof --amount 12
python -m shakecheck_sim.cli sdk-proof --amount 12 --risk 0.1
python -m shakecheck_vault.cli cosign --amount 250
python -m shakecheck_vault.cli pair --confirmed
python -m shakecheck_vault.cli registry --path reports/vault-registry-demo.json
python -m shakecheck_stationary.cli status --platform windows --node-id windows-stationary-dev
python -m shakecheck_stationary.cli status --platform linux --node-id linux-stationary-dev
python -m shakecheck_stationary.cli status --platform macos --node-id macos-stationary-dev
python -m shakecheck_stationary.cli pairing-code --platform linux --node-id linux-stationary-dev --ttl-seconds 600
python -m shakecheck_stationary.cli serve --platform linux --node-id linux-stationary-dev --port 8765 --ingest-token local-pairing-token-123 --rate-limit-per-minute 60
python -m unittest discover -s tests
```

구조:

- `shakecheck_sdk/`: 앱들이 공유할 SDK model/state machine
- `shakecheck_sdk/decision.py`: 앱 표시용 즉시/보류/거절/risk decision
- `shakecheck_sdk/context.py`: raw sensor를 privacy-safe context summary로 변환
- `docs/strategic-response-ko.md`: 물리 계층/OS/부트스트래핑 비판 반영 로드맵
- `docs/synthetic-simulation-ko.md`: 실측 없이 synthetic prior로 구동 검증하는 원칙
- `shakecheck_sim/`: 가능성 검증 simulator와 local proof prototype
- `reports/simulator-gui.html`: policy lab, campaign matrix, scenario compare, CSV/JSON export가 있는 interactive simulator GUI
- `apps/android/`: Android 앱 계획과 초기 스캐폴드
- `apps/apple/`: Apple handheld 앱 SwiftUI 스캐폴드
- `apps/windows/`, `apps/linux/`, `apps/macos/`: OS별 stationary server 앱 스캐폴드
- `apps/ios/`: 기존 iOS 계획 문서
- `apps/desktop/`: 기존 PC Vault/stationary node 계획 문서
- `shakecheck_stationary/`: cross-platform stationary server prototype
  - `GET /status`
  - `POST /ingest/receipt`
  - `POST /ingest/echeck`
  - `POST /ingest/calibration`
  - POST ingest endpoints require `X-ShakeCheck-Token` when the server is run with `--ingest-token`.
  - Ingest is schema-checked and idempotent by receipt/eCheck/calibration key.
  - POST ingest is rate-limited per client/token bucket and returns `429` on overload.
- `shakecheck_vault/`: PC Vault policy/CLI prototype
- `apps/windows-mobile/`: Windows tablet/handheld 앱 계획과 초기 스캐폴드
- `docs/`: 개발 계획과 platform 계약

주의:

- 현재 로컬 proof의 서명은 Python 표준 라이브러리만 쓰기 위한 HMAC 기반 모델이다.
- 실제 제품에서는 ML-DSA/ML-KEM 또는 hybrid PQ crypto, OS별 BLE/Wi-Fi/UWB API, secure enclave/keychain 연동이 필요하다.
- 물리 신뢰도(`PhysicalAssurance`)가 없는 receipt는 즉시 승인 대상으로 보지 않는다.
- 이 prototype의 우선 목적은 mainnet 구현이 아니라 synthetic data 기반 Proof-of-Encounter SDK와 티켓/물류/오프그리드 현장 데모의 공격 모델을 빠르게 검증하는 것이다.
