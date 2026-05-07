# ShakeCheck 전체 시스템 구현 가능성 및 100년 유지 검증

작성일: 2026-05-07  
목적: 지금까지의 ShakeCheck 설계를 실제 구현 가능한 `check`, 채굴, 보안, 경제, 장기 유지 관점에서 통합 검증한다.

관련 문서:
- `shakecheck-feasibility-memo-ko.md`
- `shakecheck-density-scenario-validation-ko.md`
- `shakecheck-global-operability-architecture-ko.md`
- `shakecheck-integrity-conditions-ko.md`
- `shakecheck-mining-game-economics-ko.md`
- `shakecheck-online-bilateral-pending-ko.md`
- `shakecheck-guarantor-witness-credit-ko.md`
- `shakecheck-personal-pc-vault-ko.md`
- `shakecheck-stationary-node-economics-ko.md`
- `shakecheck-scaled-stationary-operator-ko.md`
- `shakecheck-privacy-preserving-auth-ko.md`

## 1. 최종 판정

ShakeCheck는 `조건부로 구현 가능`하다.

단, 아래 네 가지를 동시에 받아들여야 한다.

1. 모든 지역에서 같은 방식으로 즉시 결제되는 시스템은 아니다.
2. 채굴은 결제와 분리된 `게임형 Proof-of-Shake`여야 한다.
3. 고정형 PC와 대규모 고정 인프라 사업자는 `서비스 노드`이지 합의 권력자가 아니다.
4. 100년 유지는 hard cap만으로는 어렵고, 수수료 sink와 유지 채굴 예산을 함께 써야 한다.

이 조건을 만족하면 ShakeCheck는 다음 문장으로 정의할 수 있다.

> ShakeCheck는 사람의 실제 이동과 새로운 물리적 접촉을 게임형 채굴 자원으로 쓰고, 거래는 지역 밀도와 신뢰 보조 수단에 따라 즉시 승인·조건부 승인·보류 정산으로 처리하는 적응형 탈중앙 결제 프로토콜이다.

## 2. 시스템 전체 그림

```mermaid
flowchart TD
    M["Mobile Device<br/>일상 결제, Proof-of-Shake, 목격"] --> L1["Local Check Layer<br/>BLE/Wi-Fi/UWB/GNSS, witness"]
    PC["Personal PC Vault<br/>2차 승인, time lock, freeze"] --> TX["Transaction Policy"]
    S["Stationary Node<br/>검증, 저장, relay, randomness"] --> SET["Settlement Layer"]
    O["Scaled Stationary Operator<br/>custody, liquidity, merchant settlement"] --> SET
    L1 --> TX
    TX --> SET
    SET --> LEDGER["Final Ledger"]
    GAME["Mining Quest Layer<br/>VRF challenge, treasure cell"] --> L1
    FEE["Fee Sink<br/>burn, mining pool, service pool"] --> GAME
    FEE --> S
```

핵심 분리:

```text
PaymentCheck != MiningReward
MobileMiningReward != StationaryServiceReward
PersonalVault != GuarantorVault
ScaledOperator != ConsensusPower
```

이 분리가 깨지면 중앙화 또는 사기 유인이 생긴다.

## 3. 반드시 유지해야 하는 불변조건

ShakeCheck가 장기적으로 유지되려면 아래 조건은 프로토콜 수준에서 강제해야 한다.

```text
Integrity(tx) =
  CryptoValid(tx)
  and BalanceHeld(tx)
  and NonceUnique(tx)
  and I_devloc >= I_min(Level)
  and amount <= L_max(Level, Trust, I_devloc)
  and (
    m_eff >= m_min(Level)
    or AnchorValid(tx)
    or GuaranteeScore >= amount * RequiredCoverageRatio
    or PendingOnly(tx)
  )
  and EV_attack < 0
  and EV_collusion < 0
```

채굴 조건:

```text
MintReward(shake) iff
  ValidChallenge(challenge_id)
  and ValidShake(proof)
  and MiningScore >= Score_min
  and NotDuplicate(shake)
  and NotCliqueFarm(shake)
  and RewardCapsNotExceeded(account, cluster, cell)
```

장기 경제 조건:

```text
Mint_new <= Burn + Lost
```

중앙화 방지 조건:

```text
OperatorBalance does not increase ConsensusPower
InternalOperatorTrade != ProofOfShake
CustomerDeposits cannot be used as GuarantorBond
StationaryReward != MobileMiningReward
```

개인 인증 확장 조건:

```text
PrivacyValid(event) iff
  RawSignalNeverLeavesDevice
  and NoGlobalStableIdentifier
  and NoPlainLocationHistory
  and NoPlainSocialGraph
  and PurposeBoundCommitment
  and EpochRotation
  and KAnonymityGate
  and UserConsentForActiveWitness
  and ProofRevealsOnlyPredicate
```

따라서 ShakeCheck가 인증해야 하는 것은 사용자의 원본 생활 데이터가 아니라 `AuthConfidence >= threshold` 같은 조건 만족이다. 기기 목록, 무선 신호 원본, 위치/시간 기록, 주변 witness의 실제 신원, 사회적 연결 원본, 행동 패턴 원본은 protocol data가 되면 안 된다.

## 4. Level별 실제 구현 판정

| Level | 이름 | 가능성 | 최종성 | 주요 리스크 | 구현 판정 |
| --- | --- | --- | --- | --- | --- |
| 1 | Dense Ambient Instant | 높음 | 빠름 | witness 공모, GPS spoofing | 구현 가능 |
| 2 | Assisted Instant | 높음 | 빠름~짧은 보류 | anchor 의존 | 구현 가능 |
| 3 | Online Deferred Settlement | 중간~높음 | 지연 | 이중지불, 보류 실패 | 구현 가능 |
| 4 | Online Bilateral Pending | 중간 | 외부 인정 전 없음 | 수신자 오해, 보류 악용 | 제한적으로 가능 |

결론:

- Level 1~2는 결제 제품으로 바로 이해 가능하다.
- Level 3~4는 수표/카드 승인처럼 `조건부 상태`를 사용자에게 명확히 보여줘야 한다.
- Level 4를 “결제 완료”라고 표현하면 시스템 신뢰가 무너진다.

## 5. 수수료와 100년 유지 모델

초기 수수료 `0.3% + 0.01 V`는 부트스트랩에는 가능하지만, 장기에는 너무 커질 수 있다.  
따라서 수수료는 고정값이 아니라 목표 보안/채굴 예산에 맞춰 조절되어야 한다.

기본식:

```text
Fee_tx = max(F_min, f_rate(t) * amount + f_fixed(t))
```

수수료 분배 v1:

| 항목 | 비율 | 목적 |
| --- | ---: | --- |
| `MobileMiningPool` | 40% | 게임형 Proof-of-Shake |
| `StationaryServicePool` | 20% | 고정 노드 검증/저장/relay |
| `Burn` | 25% | 공급 sink |
| `Reserve` | 10% | 분쟁/보험/운영 |
| `ProtocolSecurity` | 5% | settlement 보안 |

수수료 controller:

```text
target_fee_pool =
  target_mining_budget
  + target_stationary_budget
  + target_security_budget
  + target_burn
```

```text
f_rate(t) =
  clamp(
    f_min,
    f_max,
    (target_fee_pool / annual_volume) - (f_fixed / avg_amount)
  )
```

권장:

- 초기 `f_rate = 0.20%~0.30%`
- 성장기 `0.05%~0.15%`
- 성숙기 `0.02%~0.05%`

## 6. 사용자 증가에 따른 100년 수수료/채굴 지속성

아래는 하나의 보수적 예시다. 실제 경제 설계에서는 `V`의 구매력, 평균 결제액, 유통량 목표를 다시 고정해야 한다.

| 시점 | 활성 사용자 | 수수료율 | 연 거래 수 | 연 거래액 | 연 수수료 풀 | 공급 대비 수수료 | 모바일 채굴 풀 | 공급 대비 burn |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1년 | 10,000 | 0.300% | 1,825,000 | 14,600,000 V | 62,050 V | 0.06% | 24,820 V | 0.02% |
| 3년 | 1,000,000 | 0.200% | 292,000,000 | 2,336,000,000 V | 6,132,000 V | 0.61% | 2,452,800 V | 0.15% |
| 7년 | 20,000,000 | 0.100% | 7,300,000,000 | 73,000,000,000 V | 87,600,000 V | 1.75% | 35,040,000 V | 0.44% |
| 20년 | 100,000,000 | 0.050% | 43,800,000,000 | 525,600,000,000 V | 306,600,000 V | 3.07% | 122,640,000 V | 0.77% |
| 50년 | 150,000,000 | 0.030% | 76,650,000,000 | 1,073,100,000,000 V | 360,255,000 V | 3.00% | 144,102,000 V | 0.75% |
| 100년 | 200,000,000 | 0.020% | 109,500,000,000 | 1,642,500,000,000 V | 350,400,000 V | 2.34% | 140,160,000 V | 0.58% |

해석:

- 사용자 증가에 따라 채굴 풀은 계속 유지된다.
- 성숙기에는 수수료율을 낮춰도 거래량이 커서 채굴과 고정 노드 보상이 유지된다.
- 공급 대비 burn이 `0.5%~0.8%` 수준이면 유지 발행 `0.5%~1.5%`와 균형을 맞출 수 있다.

장기 공급 제어:

```text
NetSupplyGrowth = Mint_new - Burn - Lost
```

목표:

```text
NetSupplyGrowth ≈ 0 over long horizon
```

ASCII 그림:

```text
초기:  Mint >>> Burn        공급 증가
성장:  Mint  ~= Burn+Lost   안정화 시작
유지:  Mint  <= Burn+Lost   100년 지속 가능
```

## 7. 보물찾기형 채굴 지속성

보물찾기 채굴은 1등 독식이 아니라 시간/순위 지수감쇠 방식이 맞다.

```text
Reward_k = R_0 * exp(-λ_rank * (k - 1)) * exp(-λ_time * Δt_k)
```

권장:

- `T_window = 30~90분`
- `λ_rank = 0.35`
- `λ_time = ln(2) / 30분`
- 1 Shake 최대 보상 `0.1~1.0 V`
- 계정 일일 채굴 cap `3~10 V`
- cluster 일일 cap `5~20 V`

순위 보상 예시:

```text
1등  1.00 V |■■■■■■■■■■
2등  0.70 V |■■■■■■■
3등  0.49 V |■■■■■
4등  0.34 V |■■■
5등  0.24 V |■■
10등 0.04 V |·
```

Privacy 조건:

```text
HintAllowed(cell, time) iff
  k_anonymity(cell, time) >= 20
  and CellIsSafe(cell)
  and NotSensitivePlace(cell)
```

즉, 사람을 숨기고 찾는 게임이 아니라 `조건과 장소 cell`을 찾는 게임이어야 한다.

## 8. 16개 시나리오 검증

### 8.1 편의점 소액 결제, 서울 도심

입력:

- 금액 `3 V`
- 30m 내 참여자 충분
- `m_eff = 3.4`
- `I_devloc = 0.85`

처리:

```text
Level = 1
S'_tx >= Θ_tx
available_receiver += amount
```

판정: 안정적. 즉시 결제 가능.

### 8.2 지하철역에서 커피 결제, 혼잡하지만 clique 위험 낮음

입력:

- 금액 `5 V`
- witness 많음
- crowd density 높음

위험:

- broadcasting 장비는 많지만 독립 사람 수를 추정해야 함

처리:

- 설치된 witness 중심
- ambient broadcast는 보조 신호
- 과밀 cell 보상은 감소

판정: 결제 가능. 채굴 보상은 과밀 감쇠 필요.

### 8.3 서울 골목 심야 P2P 송금

입력:

- 금액 `8 V`
- witness 0~1
- 온라인 상태

처리:

```text
Level = 3 or 4
SenderHold
pending_receiver += amount
external recognition 대기
```

판정: 즉시 완료는 불가. 보류 수취로 가능.

### 8.4 농어촌 상점 결제

입력:

- 금액 `12 V`
- ambient witness 부족
- 상점 hub 있음

처리:

```text
Level = 2
AnchorValid(tx)
짧은 보류 또는 조건부 즉시 승인
```

판정: hub가 있으면 안정적. hub 없으면 Level 3으로 내려가야 함.

### 8.5 미국 중부형 저밀도 개인 간 거래

입력:

- 금액 `20 V`
- 주변 witness 없음
- 셀룰러/위성 백홀 있음

처리:

```text
Level = 4
BilateralSigned
SenderHold
pending claim only
T_expiry = 12~24h
```

판정: 최종 결제가 아니라 조건부 청구권으로만 가능.

### 8.6 고액 중고차 거래

입력:

- 금액 `5,000 V`
- 당사자 대면
- witness 2명
- 보증자 2명
- PC Vault 사용

필수 조건:

```text
PCVaultSignature
TimeLock >= 24h
GuaranteeScore >= amount * 1.5
EV_collusion < 0
```

판정: 즉시 완료 불가. escrow-like 보류, 보증, time lock으로 가능.

### 8.7 주택 계약금 또는 사업 대금

입력:

- 금액 `50,000 V+`
- 개인 간 직접 결제

필수:

- PC Vault
- 다중 보증자 또는 기관형 자기자본 보증
- 장기 time lock
- 법적 계약 hash
- settlement finality 후 사용 가능

판정: ShakeCheck 단독 현장 witness로 처리하면 안 됨. 보류 정산+계약형 settlement로 가능.

### 8.8 모바일 도난 후 공격자 송금

입력:

- 공격자가 모바일 잠금 해제 성공
- 새 수신자에게 고액 송금 시도

처리:

```text
amount > DailyLimit
PCVaultSignature missing
Reject or Scheduled
```

판정: PC Vault가 있으면 큰 금액 보호 가능. PC Vault 없으면 Daily/Guarded 한도 설계가 중요.

### 8.9 피싱 사이트가 정상 서명 유도

입력:

- 사용자가 속아서 모바일 서명
- 수신자는 새 주소
- 금액 중간 이상

처리:

- PC 화면에 사람이 읽는 거래 내용 표시
- 새 수신자 delay
- time lock

판정: PC Vault가 user intent firewall 역할을 한다.

### 8.10 보증자와 수신자 공모

입력:

- 보증자와 수신자가 사기 수익 공유

필수 방어:

```text
EV_collusion < 0
Independence(G,R) >= 0.7
Concentration(G,R) <= c_max
LockedBond_G >= RequiredBond
```

판정: 보증자가 자기 자산을 충분히 잠그면 방어 가능. 말뿐인 보증이면 불가능.

### 8.11 반복 clique 채굴 농장

입력:

- 같은 5명이 매일 같은 장소에서 Shake 반복

처리:

```text
AntiFarmScore = exp(-μ C_cluster(t))
Reward -> 0
```

판정: 보상은 0에 수렴해야 함. 결제 자체는 가능하되 채굴 보상은 제거.

### 8.12 보물찾기 챌린지 1등 경쟁

입력:

- Hidden Cell Challenge 공개
- 여러 참여자가 같은 cell 탐색

처리:

```text
Reward_k = R_0 * exp(-λ_rank(k-1)) * exp(-λ_time Δt)
```

안전:

- 위험 cell 제외
- `k_anonymity >= 20`
- 운전 중 채굴 금지

판정: 게임성 가능. 1등 독식은 피해야 함.

### 8.13 대규모 고정 인프라 사업자의 내부 거래량 조작

입력:

- 내부 장부에서 거래량을 크게 만듦

처리:

```text
InternalOperatorTrade != ProofOfShake
NotInternalWashMining(tx)
```

판정: 채굴 보상과 수수료 보상에서 제외하면 영향 제한 가능.

### 8.14 고정형 PC node Sybil farming

입력:

- 한 소유자가 VM 수백 개로 Stationary Node 등록

처리:

```text
RewardCapsNotExceeded(node, owner_cluster, cell)
NotSybilNodeFarm(node)
ServiceProof required
```

판정: owner/cell cap 없으면 중앙화. cap 있으면 제한 가능.

### 8.15 저밀도 지역 Witness Rescue 채굴

입력:

- 농어촌 witness 부족 cell
- 사용자가 이동해 목격자 역할 수행

처리:

- Low-density bonus
- 과도한 보상 상한
- 반복 clique 감쇠

판정: 네트워크 공공재로 유효. 지역 활성화에 도움.

### 8.16 PC Vault 분실

입력:

- 사용자가 PC를 잃어버림
- Vault 자산 접근 불가

처리:

```text
RecoveryQuorum = 2 of 3 or 3 of 5
RecoveryDelay = 7~30 days
old vault can object
```

판정: 복구 가능. 단, 복구가 너무 빠르면 공격면이 커짐.

## 9. 시나리오 판정 표

| # | 상황 | 기본 Level | 즉시성 | 안정성 | 필수 조건 |
| ---: | --- | --- | --- | --- | --- |
| 1 | 도심 소액 결제 | 1 | 즉시 | 높음 | `m_eff>=3`, `I_devloc>=0.7` |
| 2 | 지하철/혼잡 결제 | 1 | 즉시 | 높음 | 독립성 감쇠 |
| 3 | 심야 골목 P2P | 3~4 | 지연 | 중간 | hold + pending |
| 4 | 농어촌 상점 | 2 | 짧은 보류 | 높음 | hub anchor |
| 5 | 저밀도 P2P | 4 | 지연 | 중간 | online hold |
| 6 | 중고차 | 3 + 보증 | 지연 | 높음 | PC Vault, 보증자 |
| 7 | 주택/사업대금 | 계약형 settlement | 지연 | 높음 | 다중 보증, time lock |
| 8 | 모바일 도난 | 정책 방어 | 차단 | 높음 | Daily limit, PC Vault |
| 9 | 피싱 | 정책 방어 | 지연/차단 | 중간~높음 | 새 수신자 delay |
| 10 | 보증자 공모 | 보증 검증 | 조건부 | 중간 | `EV_collusion<0` |
| 11 | clique 채굴 | mining reject | 없음 | 높음 | AntiFarmScore |
| 12 | 보물찾기 | mining | epoch 지급 | 중간~높음 | safety/privacy filter |
| 13 | 대규모 내부거래 | reward reject | 없음 | 높음 | 내부거래 제외 |
| 14 | PC Sybil node | service cap | 제한 | 중간 | owner/cell cap |
| 15 | Witness Rescue | mining | epoch 지급 | 높음 | low-density cap |
| 16 | PC Vault 분실 | recovery | 지연 | 높음 | recovery delay |

## 10. 논리적 허점과 해결 상태

| 허점 | 위험도 | 현재 해결책 | 남는 과제 |
| --- | --- | --- | --- |
| GPS spoofing | 높음 | `I_devloc`, 다중 신호 | 실제 모바일 구현 검증 |
| 같은 사람 다기기 | 높음 | person cluster 감쇠 | privacy-preserving cluster 연구 |
| witness 공모 | 높음 | `m_eff`, clique 감쇠 | 공모 시장 탐지 |
| 저밀도 witness 부족 | 높음 | Level 3/4, hub, 보증 | UX 명확화 |
| 보증자-수신자 공모 | 높음 | `EV_collusion<0`, slashing | 보증자 시장 설계 |
| 채굴 농장 | 높음 | reward cap, AntiFarmScore | 봇 탐지 |
| 고정 노드 중앙화 | 중간 | owner/cell cap | 소유자 cluster 탐지 |
| 대규모 사업자 영향 | 중간 | 권한 제한, proof-of-reserves | 외부 감사 |
| PC Vault 감염 | 중간 | time lock, recovery | hardware key 지원 |
| 100년 발행 안정 | 중간 | fee controller, burn/lost | 거버넌스 최소화 |

중요한 미해결 연구:

1. privacy-preserving person cluster
2. 모바일 OS 제약 아래 안정적인 BLE/Wi-Fi/UWB proof
3. 보물찾기 cell safety oracle
4. 대규모 operator proof-of-reserves 표준
5. governance를 최소화한 parameter controller

## 11. 중앙집권 방지 구조

ShakeCheck가 중앙집권화되지 않으려면 `큰 역할 하나`가 아니라 `서로 다른 역할들의 상호 견제`가 필요하다.

```mermaid
flowchart LR
    A["Mobile users<br/>Proof-of-Shake"] -- "new links" --> P["Protocol"]
    B["Witnesses<br/>fact evidence"] -- "presence proof" --> P
    C["PC Vaults<br/>intent firewall"] -- "2nd approval" --> P
    D["Stationary Nodes<br/>service proof"] -- "settlement/storage/relay" --> P
    E["Scaled Operators<br/>liquidity/custody"] -- "market service only" --> P
    P --> F["No single role controls<br/>consensus + mining + custody + governance"]
```

금지 조합:

```text
NoActor may control:
  ConsensusPower
  + MiningReward
  + CustodyAssets
  + GuarantorBond
  + GovernanceMajority
```

현실적으로 완전한 무권력 상태는 불가능하다.  
대신 어떤 주체도 여러 권한을 동시에 묶어 시스템을 지배하지 못하게 해야 한다.

## 12. 실제 구현 로드맵

### Phase A: 시뮬레이터

구현:

- Level decision engine
- `m_eff`, `I_devloc`, `L_max`, `EV_attack`
- fee controller
- mining reward simulator
- 16개 시나리오 replay

성공 조건:

```text
No scenario violates:
  available balance only after valid finality
  reward cap
  EV_attack < 0
```

### Phase B: 로컬 Proof-of-Shake 프로토타입

구현:

- BLE/Wi-Fi/UWB 가능한 범위 확인
- QR fallback
- witness 서명
- coarse cell commitment
- mobile attestation

성공 조건:

- 도심 소액 결제 Level 1 재현
- 반복 clique 보상 감쇠 재현
- 위치 spoof 리스크 증가 재현

### Phase C: 결제 state machine

구현:

- SenderHold
- pending/captured/settled
- expiry/reversal/dispute
- PC Vault co-sign
- recovery/freeze

성공 조건:

- 이중지불 불가
- Level 4는 available balance 증가 없음
- 고액 거래는 time lock 없이는 불가

### Phase D: 경제 테스트넷

구현:

- fee sink
- mining quest
- stationary service reward
- scaled operator registry

성공 조건:

- 채굴 보상 농장화 방지
- Stationary node 중앙화 cap 작동
- fee controller 안정

## 13. 구현 가능/불가능 경계

가능:

- 소액 도심 결제
- 농어촌 hub 기반 결제
- 온라인 보류 수취
- PC Vault 기반 고액 보호
- 보증자 기반 한도 확장
- 게임형 채굴
- 고정형 PC 서비스 보상
- 대규모 인프라 사업자 제한적 참여

불가능하거나 하면 안 되는 것:

- 전 세계 어디서나 같은 즉시성
- 주변 witness 없는 거래를 즉시 최종 결제로 표시
- GPS만으로 위치 증명
- 거래량만으로 채굴 보상
- 고객 예치금을 자동 보증금으로 사용
- 고정형 PC가 움직임 채굴을 대체
- hard cap만으로 100년 채굴 지속

## 14. 최종 결론

ShakeCheck는 구현 가능한 check가 될 수 있다.  
하지만 구현 가능한 형태는 처음 아이디어보다 더 엄격하다.

최종 설계 원칙:

1. 결제 check와 채굴 reward를 분리한다.
2. 즉시 결제와 보류 결제를 명확히 구분한다.
3. 최종 사용 가능 잔액은 충분한 외부 인정 이후에만 증가한다.
4. 사람/기기/장소 신규성은 보상 자원이지 단독 합의 원천이 아니다.
5. 보증자는 자기 자산을 잠그는 opt-in underwriter일 때만 유효하다.
6. PC Vault는 고액 보호용 user intent firewall이다.
7. 고정형 PC와 대규모 사업자는 서비스 제공자이지 채굴자나 합의 권력자가 아니다.
8. 채굴은 보물찾기형 게임이어야 하지만 privacy와 안전 cell 조건을 지켜야 한다.
9. 수수료 sink와 burn/lost 균형이 있어야 100년 유지가 가능하다.
10. 중앙집권 방지는 “큰 주체가 없음”이 아니라 “큰 주체가 여러 권한을 동시에 갖지 못함”으로 구현한다.
11. 인증 layer는 개인 원본 데이터를 공개하지 않고 맥락 일관성만 증명해야 한다.

100년 유지 최종 판정:

```text
Sustainable for 100 years iff
  Mint_new <= Burn + Lost over maintenance phase
  and FeeController adapts downward as volume grows
  and RewardCaps prevent professional extraction
  and Governance cannot be captured by balance/custody/service operators
  and Payment finality never exceeds available evidence
```

따라서 현재 설계는 `논리적으로 유지 가능`하다.  
다만 바로 제품화할 수 있는 완성 프로토콜은 아니며, 먼저 시뮬레이터와 제한된 지역 테스트넷으로 위 조건들이 실제 데이터에서도 성립하는지 검증해야 한다.
