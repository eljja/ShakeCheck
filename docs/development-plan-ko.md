# ShakeCheck 개발 계획

작성일: 2026-05-10

목표는 한 번에 모든 앱을 완성하는 것이 아니라, 같은 protocol core를 공유하는 SDK와 검증 가능한 simulator를 먼저 고정한 뒤 Android, iOS, desktop 앱을 얹는 것이다.

## 1. 프로그램 구성

| 프로그램 | 1차 목적 | 필수 여부 | 현재 상태 |
|---|---|---:|---|
| Core SDK | receipt, commitment, nullifier, score, state machine | 필수 | Python SDK 시작 |
| Simulator | 지역/공모/경제/채굴 검증 | 필수 | Python prototype 있음 |
| Android App | BLE/Wi-Fi/GNSS local proof, wallet, mining quest | 필수 | 스캐폴드 시작 |
| Apple App | Nearby proof, wallet, blind hunt, Secure Enclave 준비 | 필수 | SwiftUI 스캐폴드 시작 |
| Windows Stationary App | PC Vault, stationary node, recovery guard | 필수 | stationary server 스캐폴드 시작 |
| Linux Stationary App | community stationary witness, relay, calibration collector | 필수 | stationary server 스캐폴드 시작 |
| macOS Stationary App | PC Vault, Apple calibration collector, stationary witness | 필수 | stationary server 스캐폴드 시작 |
| Desktop App | 공통 PC Vault/stationary node 설계 문서 | 필수 | 설계 유지 |
| Windows Mobile/Tablet App | Windows 태블릿/휴대형 기기용 wallet/witness | 선택 필수 | 스캐폴드 시작 |
| Settlement Node | pending/capture/final 상태와 batch root | 2단계 | 설계 필요 |
| Explorer/Monitor | 공개 root, nullifier set, reward 통계 | 2단계 | 설계 필요 |
| Auth SDK | 로그인/복구/봇 방지용 confidence proof | 2단계 | Core SDK에서 분기 |
| Ticket Demo | 오프라인 티켓 활성화/fallback UX | 1단계 | 전략상 우선 데모 |
| Logistics Demo | 물류/순찰 교차 검증 감사 receipt | 1.5단계 | Ticket 이후 |

전략 조정:

- 범용 L1/testnet은 현장형 Proof-of-Encounter SDK가 false accept/false reject 수치를 낸 뒤 재개한다.
- SDK 즉시 승인은 `PhysicalAssurance`가 충분할 때만 허용한다.
- 초기 상업 데모는 오프라인 티켓 인증을 우선한다.
- 실측 로그를 필수 입력으로 보지 않고, synthetic platform/attack profile만으로 먼저 구동 검증한다.

## 2. 개발 순서

### Phase 0: 저장소와 계약 고정

목표:

- 앱들이 공유할 protocol model을 고정한다.
- simulator와 SDK가 같은 score/state machine을 쓰게 한다.
- platform-specific API는 adapter 계약으로 분리한다.

완료 조건:

- `shakecheck_sdk` 패키지 존재
- receipt/state machine 테스트 존재
- Android/iOS/desktop 개발 계약 문서 존재

### Phase 1: Local Proof SDK

목표:

- device binding
- rotating pseudonym
- purpose-bound commitment
- sender/receiver/witness receipt
- auth/payment/mining state machine
- privacy policy validation

제외:

- 실제 BLE scan
- 실제 PQ crypto
- ZK proof

이유: 먼저 protocol shape가 맞는지 검증해야 한다.

### Phase 2: Simulator/SDK Hardening

목표:

- simulator score와 SDK score를 통합한다.
- p_bad, m_eff, density sensitivity calibration을 자동 생성한다.
- 앱 개발 전에 지역/공모/보류 조건의 기본값을 검증한다.
- 릴레이 공격, person cluster 불확실성, platform reliability를 SDK gate로 반영한다.
- Android/iOS/background/fallback/stationary synthetic observation을 simulator에 연결한다.
- handheld/stationary 앱들이 공유할 `AppNodeManifest`와 `TreasureEpochContract`를 고정한다.

완료 조건:

- calibration report 생성
- SDK score/evaluation 테스트
- public envelope privacy 테스트
- physical assurance가 없거나 약한 receipt는 instant approval을 받지 못하는 테스트
- synthetic observation이 report, Monte Carlo, long-run event에 반영되는 테스트

### Phase 3: Android Local Proof App

목표:

- BLE scan prototype
- nearby witness discovery
- blind treasure local matcher
- handheld local relay/server state
- sensor calibration CSV export
- local receipt 생성
- QR/NFC fallback
- wallet state 표시
- `PhysicalAssuranceDto` 산출과 릴레이 공격 실험 로그 수집

Android를 먼저 하는 이유:

- BLE background 실험이 iOS보다 자유롭다.
- 테스트 기기 확보와 로그 수집이 쉽다.

### Phase 4: Apple Handheld App

목표:

- SwiftUI foreground hunt shell
- CoreBluetooth 기반 witness discovery
- NearbyInteraction/UWB 가능성 조사
- Keychain/Secure Enclave key 보관
- iOS background 제한 UX 설계
- blind treasure local matcher
- sensor calibration CSV export

주의:

- iOS는 background BLE 제약이 강하므로 “항상 주변 witness”를 가정하면 안 된다.

### Phase 5: Windows/Linux/macOS Stationary Apps

목표:

- PC Vault
- high-value co-sign
- device registration approval
- recovery delay
- stationary service node mode
- local settlement relay
- sensor calibration collector

stationary app은 OS별 배포 형태를 가지되, 초기 코어는 `shakecheck_stationary` Python package를 공유한다.

```text
Personal Vault Mode:
  user intent firewall
  co-sign
  freeze/recovery

Stationary Service Mode:
  receipt verify
  batch relay
  watchtower
  optional anchor
```

### Phase 6: Windows Mobile/Tablet App

목표:

- Windows 태블릿/휴대형 기기용 touch-first wallet
- QR/NFC/BLE feasibility 확인
- PC Vault pairing
- witness consent

주의:

- Windows Phone OS 자체는 primary target으로 두지 않는다.
- Desktop 앱 codebase와 최대한 공유한다.

### Phase 7: Settlement/Testnet

목표:

- pending/capture/final state
- nullifier set
- batch root
- fee/reward accounting
- challenge seed

초기에는 완전한 L1보다 deterministic testnet ledger가 우선이다.

Phase 7은 Android RF 실험과 티켓 데모에서 최소한의 성공 지표가 나온 뒤 시작한다. 지금은 testnet보다 현장 proof 품질 측정이 더 중요하다.

## 3. SDK 책임 경계

SDK가 해야 하는 일:

- protocol data structure 생성
- privacy-safe public envelope 생성
- local score 계산
- state transition 검증
- replay/nullifier 검증
- 앱별 adapter가 넘긴 sensor summary 검증

SDK가 하면 안 되는 일:

- 원본 위치/RF/social graph 업로드
- 특정 모바일 OS API 직접 호출
- 채굴 보상 최종 지급
- settlement finality 단독 판단

## 4. 앱별 adapter 계약

모든 앱은 SDK에 원본 데이터를 넘기지 않고 summary만 넘긴다.

```text
PlatformAdapter.collect_context() -> LocalContextSummary
PlatformAdapter.sign_session(payload) -> Signature
PlatformAdapter.store_secret(scope, secret) -> SecretHandle
PlatformAdapter.request_user_consent(action) -> ConsentResult
```

금지:

```text
upload raw GPS trace
upload raw Wi-Fi/BLE identifiers
upload social graph
reuse stable global device id
```

## 5. 개발 착수 기준

지금 바로 착수:

- SDK model/state machine
- simulator와 SDK score 통합
- Android BLE feasibility spike
- Desktop PC Vault policy prototype

보류:

- token launch
- public payment beta
- full ZK proof
- production PQ crypto
- real settlement mainnet

## 6. 다음 구현 순서

1. `shakecheck_sdk` score/evaluation/envelope를 먼저 강화한다.
2. simulator calibration report를 자동 생성한다.
3. Python SDK 테스트를 늘린다.
4. Synthetic Android/iOS/fallback/stationary profile로 시뮬레이터를 먼저 구동한다.
5. Android BLE spike repository/app module을 만든다.
6. 오프라인 티켓 인증 demo profile을 `apps/`에 만든다.
7. Desktop Vault prototype을 Tauri 또는 Electron 중 하나로 결정한다.
8. Windows tablet/handheld target은 desktop codebase 공유 전략으로 시작한다.
9. iOS는 synthetic background 한계를 기본 UX에 반영한다.

현재 판단:

```text
Start SDK and simulator hardening now.
Use synthetic platform profiles before any real-device dependency.
Start Android feasibility app after SDK calibration, with physical assurance logging.
Start offline ticket demo before generic payment/mainnet work.
Start desktop vault prototype in parallel after SDK envelope stabilizes.
Start Windows tablet/handheld app from desktop codebase.
Delay iOS native work until synthetic UX assumptions are stable.
```
