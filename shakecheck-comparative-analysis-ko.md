# ShakeCheck 유사 사례 비교 및 개발 착수 가치 판단

작성일: 2026-05-07  
목적: ShakeCheck와 유사한 물리 세계 기반 네트워크, proof-of-location, proof-of-connectivity, proof-of-personhood 사례를 비교하고, 실제 개발을 시작할 가치가 있는지 판단한다.

결론부터 말하면, ShakeCheck는 완전한 신생 아이디어는 아니다.  
하지만 `결제 승인`, `게임형 채굴`, `사람 근사`, `물리적 신규 접촉`, `양자내구성`, `저연산 개인 node`를 하나의 프로토콜로 묶는 구조는 기존 사례와 다르다.

따라서 개발 착수 가치는 있다.  
단, 바로 코인/메인넷부터 만들면 실패 가능성이 높고, 반드시 `시뮬레이터 -> 로컬 Proof-of-Shake -> 보류 결제 state machine -> 경제 테스트넷` 순서로 가야 한다.

---

## 1. 비교 대상

초기 논의에서 언급한 직접 유사 사례:

| 사례 | 핵심 아이디어 | ShakeCheck와의 관련성 |
|---|---|---|
| Helium Proof-of-Coverage | 무선 RF 커버리지를 보상 가능한 자원으로 사용 | 물리 무선 증명, 밀도 보상, oracle 검증 |
| Nodle Proof of Connectivity | 스마트폰 BLE/네트워크 자원을 보상 가능한 자원으로 사용 | 스마트폰 기반 참여, BLE 접촉, 앱/SDK 배포 |
| Idena | 1인 1검증자에 가까운 Proof-of-Personhood | 자본/채굴기 중심이 아닌 개인 중심 합의 |
| BrightID | 사회 그래프 기반 unique identity | 사람 근사, social graph Sybil 방어 |

추가로 반드시 비교해야 하는 사례:

| 사례 | 이유 |
|---|---|
| XYO Bound Witness / Proof of Origin | 두 기기 간 handshake를 cryptographic witness로 기록한다는 점에서 매우 가까움 |
| FOAM Proof of Location | GPS 대체형 radio beacon 위치 증명 설계 |
| World ID | 강한 proof-of-personhood를 제공하지만 중앙 하드웨어/biometric 의존이 큼 |
| 학술 PoL/Sybil 방어 연구 | RSS, channel fingerprint, ultrasound, witness presence 기반 공격 방어 근거 |
| 위치 기반 게임, 예: Pokemon GO류 | 사람을 움직이게 하는 game loop와 spoofing 방어 참고 |

---

## 2. 한 줄 판정

| 항목 | ShakeCheck가 배울 점 | 그대로 따라 하면 안 되는 점 | 개발 판단 |
|---|---|---|---|
| Helium | 물리 RF 자원을 보상하는 경제 설계 | 고정 hotspot 중심, oracle 의존, 장비 자본화 | 강하게 참고 |
| Nodle | 스마트폰 BLE 기반 DePIN 참여 | 앱 설치/동의 기반이라 ambient 전체 장비 활용과 다름 | 강하게 참고 |
| XYO | device handshake와 bound witness | 데이터 oracle이지 결제 승인망은 아님 | 가장 가까운 기술 참고 |
| Idena | 개인 중심, 저연산, 반-plutocracy | 동시 검증 ceremony UX와 확장성 한계 | 부분 참고 |
| BrightID | 사회 그래프 privacy uniqueness | 결제/합의/경제 보안 자체는 제공하지 않음 | 보조 identity로 참고 |
| FOAM | GPS 대체 radio beacon 구상 | 하드웨어 인프라 구축 난이도 높음 | 장기 참고 |
| World ID | 강한 unique human 증명 | biometric/Orb 의존은 ShakeCheck 철학과 충돌 | 선택적 보조만 |
| PoL 연구 | 공격 모델과 방어 수식 | 연구 prototype은 경제 시스템이 아님 | 필수 참고 |

---

## 3. Helium Proof-of-Coverage 비교

공식 문서 기준 현재 상태:

- Helium IoT는 Proof-of-Coverage로 hotspot의 위치, 설정, RF 커버리지를 검증한다.
- RF의 제한된 전파 거리, 거리 증가에 따른 신호 세기 감소, 빛의 속도에 가까운 전파 특성을 proof 자원으로 사용한다.
- Helium은 HIP-70 이후 자체 L1에서 Solana로 이동했고, PoC 검증은 off-chain oracle 구조로 확장되었다.
- reward는 지역별 hotspot 밀도에 따라 scaling된다. 과밀 지역은 보상이 줄고, 덜 커버된 지역은 보상 유인이 커진다.

ShakeCheck와 같은 점:

| 항목 | Helium | ShakeCheck |
|---|---|---|
| 물리 세계 증명 | RF coverage | 기기 간 Shake/witness |
| 보상 대상 | hotspot owner | 송신자, 수신자, witness, 고정 node |
| 밀도 조정 | hex density reward scaling | cell scarcity, over-density 감쇠 |
| on-chain 부담 | oracle + Solana | local proof + compressed settlement |

ShakeCheck가 가져와야 할 것:

1. `지역별 과밀 감쇠`는 필수다.
2. 모든 proof를 base layer에 직접 넣지 말고, oracle/rollup/settlement 계층으로 압축해야 한다.
3. 보상은 단순 증명 성공이 아니라 `유용한 coverage 또는 희소성`에 따라 달라져야 한다.

ShakeCheck가 버려야 할 것:

1. 고정 hotspot 중심 구조는 자본화되기 쉽다.
2. 특정 장비 구매가 채굴의 핵심이 되면 Bitcoin mining pool 문제와 비슷한 방향으로 간다.
3. oracle이 사실상 중앙 권력처럼 되면 탈중앙성을 잃는다.

평가:

Helium은 ShakeCheck의 `물리 세계 보상 경제`에 가장 중요한 선례다.  
하지만 Helium은 결제 인증망이 아니라 통신 커버리지망이다. ShakeCheck는 coverage가 아니라 `거래 위험을 낮추는 물리적 사회적 접촉`을 증명해야 하므로 더 어렵다.

핵심 교훈:

```text
PhysicalProof alone is not enough.
PhysicalProof must be combined with:
  density scaling
  anti-farm penalty
  off-chain verification
  settlement compression
```

---

## 4. Nodle Proof of Connectivity 비교

공식 문서 기준 현재 상태:

- Nodle은 스마트폰을 edge node/base station처럼 활용한다.
- 스마트폰이 BLE로 주변 IoT 장치나 센서를 읽고, 이를 blockchain/Web3 쪽으로 연결한다.
- 사용자는 스마트폰 자원, wireless radio, bandwidth 제공에 대해 NODL 보상을 받을 수 있다.
- 2024년 기준 Nodle은 zkSync Era로 이동해 확장성, 낮은 수수료, Ethereum 보안 모델 활용을 강조한다.

ShakeCheck와 같은 점:

| 항목 | Nodle | ShakeCheck |
|---|---|---|
| 주 장비 | 스마트폰 | 스마트폰 + wearable + PC + anchor |
| 무선 방식 | BLE 중심 | BLE/Wi-Fi/UWB/ambient signal |
| 참여 방식 | 앱/SDK 설치와 동의 | 앱 설치 node + 제한적 ambient 관측 |
| 보상 논리 | connectivity 제공 | 신규 Shake와 witness 제공 |

ShakeCheck가 가져와야 할 것:

1. 스마트폰을 네트워크 인프라로 쓰는 것은 실현 가능성이 있다.
2. 모바일 OS 제약 때문에 앱/SDK 설계가 핵심이다.
3. L2/rollup 계층을 활용하는 방향은 현실적이다.

ShakeCheck가 버려야 할 것:

1. 단순 BLE 관측만으로 결제 보안까지 보장할 수 있다고 보면 안 된다.
2. 사용자가 동의하지 않은 주변 장비는 `cryptographic witness`가 될 수 없다.
3. ambient broadcast를 경제적 증거로 과대평가하면 privacy와 조작 문제가 생긴다.

평가:

Nodle은 ShakeCheck의 `스마트폰 기반 저연산 참여` 가능성을 보여준다.  
하지만 Nodle은 “connectivity가 있었다”를 증명하는 쪽이고, ShakeCheck는 “이 거래가 안전하게 승인될 수 있다”를 판단해야 한다. 결제 위험이 들어오면 요구 보안 수준이 훨씬 높아진다.

중요 결론:

```text
Ambient device observation can increase context score.
It cannot replace signed witness consent.
```

따라서 ShakeCheck에서 주변 모든 broadcasting 장비는 다음처럼 써야 한다.

| 용도 | 가능 여부 | 설명 |
|---|---|---|
| 환경 밀도 추정 | 가능 | 주변 signal 개수, 다양성, 이동성 |
| spoofing 탐지 보조 | 가능 | GPS와 RF 환경 불일치 탐지 |
| 신규성 보조 점수 | 제한적 가능 | 익명화/해시화된 변화량만 사용 |
| 거래 witness 서명 | 불가능 | 소유자 동의와 private key 서명이 필요 |
| 채굴 보상 수령 | 불가능 | 보상 대상은 명시 참여 node여야 함 |

---

## 5. XYO Bound Witness 비교

공식 문서 기준 현재 상태:

- XYO의 Bound Witness는 두 device가 서로 interaction을 기록하고 서명하여 proximity와 event authenticity를 증명하는 구조다.
- Bound Witness는 Proof of Origin, Proof of Location, real-world data validation의 기반으로 설명된다.
- XYO는 Bound Witness Tree와 rollup 개념으로 많은 proof를 압축하는 구조도 제시한다.

ShakeCheck와 같은 점:

| 항목 | XYO | ShakeCheck |
|---|---|---|
| 핵심 단위 | device handshake | Shake |
| 증명 방식 | mutual signing | PQ 또는 hybrid mutual signing |
| 물리 근접성 | Bound Witness | sender/receiver/witness proximity |
| 확장 방식 | Bound Witness Tree, rollup | compressed settlement |

ShakeCheck가 가져와야 할 것:

1. `두 device가 같은 event를 각각 서명한다`는 구조는 매우 중요하다.
2. 원본 event를 모두 chain에 올리지 말고 tree/rollup으로 압축해야 한다.
3. proof는 단일 위치 claim보다 chain of interactions로 쌓일수록 강해진다.

ShakeCheck가 다르게 해야 할 것:

1. XYO는 데이터 신뢰 layer에 가깝고, ShakeCheck는 결제 승인 layer다.
2. XYO식 Bound Witness만으로는 금액 한도, 보류, 보증, 수수료, double spend를 해결하지 않는다.
3. ShakeCheck는 `payment risk engine`이 필요하다.

평가:

XYO는 기술적으로 가장 가까운 선행 사례다.  
ShakeCheck가 XYO와 차별화되려면 “handshake proof를 기록한다”가 아니라 다음까지 가야 한다.

```text
BoundWitness -> RiskScore -> PaymentState -> SettlementFinality -> RewardEconomics
```

즉, ShakeCheck의 차별점은 Bound Witness 자체가 아니라 `Bound Witness를 결제 승인과 채굴 경제에 연결하는 방식`이다.

---

## 6. Idena 비교

공식 사이트 기준 현재 상태:

- Idena는 Proof-of-Person blockchain으로, 2019년부터 live라고 설명한다.
- validator가 되려면 unique person임을 증명해야 한다.
- 검증은 동시 validation ceremony와 FLIP puzzle을 통해 이뤄진다.
- GPU나 채굴 장비 없이 PC, 노트북, Raspberry Pi로 node 참여가 가능하다는 점을 강조한다.
- 보상은 자본이 큰 staking pool보다 개인에게 유리하게 설계하려고 한다.

ShakeCheck와 같은 점:

| 항목 | Idena | ShakeCheck |
|---|---|---|
| 목표 | 1-person-1-vote | 사람 근사 |
| 반대 대상 | plutocracy, staking pool | mining pool, capitalized node |
| 연산량 | 낮음 | 낮음 |
| 참여 단위 | 사람 검증자 | device/person cluster |

ShakeCheck가 가져와야 할 것:

1. 개인 중심 보상 철학.
2. 자본이 많아도 한계수익이 줄어드는 설계.
3. 저연산 node 참여.

ShakeCheck가 버려야 할 것:

1. 동시 ceremony는 결제망 UX와 맞지 않는다.
2. 사람이 puzzle을 풀어야 하는 구조는 채굴 게임성과 다르다.
3. global synchronous validation은 100년 결제 인프라로는 부담이 크다.

평가:

Idena는 ShakeCheck의 `개인 중심 탈중앙성` 철학에 중요하다.  
하지만 ShakeCheck는 완전한 1인 1계정 증명이 아니라 `기기 기반 사람 근사`를 목표로 해야 한다.

결론:

```text
ShakeCheck should not promise 1-person-1-account.
ShakeCheck should promise bounded influence per estimated person cluster.
```

---

## 7. BrightID 비교

공식 FAQ 기준 현재 상태:

- BrightID는 한 사람이 어떤 시스템에 한 번만 존재하는지 확인하기 위한 privacy-first social identity network다.
- 개인 정보를 수집하지 않고 unique identity 문제를 해결하려 한다.
- 그룹은 서로 잘 아는 소수의 사람들을 기반으로 unique person을 증명하기 위한 수단이다.
- voting, reviews, free trials, UBI, referral abuse 방지 등에 적합하다고 설명한다.

ShakeCheck와 같은 점:

| 항목 | BrightID | ShakeCheck |
|---|---|---|
| Sybil 방어 | 사회 그래프 | 물리 Shake + 사회 그래프 보조 |
| privacy | 개인 정보 최소화 | 개인 정보 최소화 필요 |
| 사람 단위 | unique person | person cluster |
| 경제 보안 | 직접 제공하지 않음 | 결제/채굴 보안 필요 |

ShakeCheck가 가져와야 할 것:

1. 사람 근사에는 social graph가 유용하다.
2. 작은 그룹 기반 uniqueness 검증은 기기 수 과다 문제를 줄인다.
3. 개인정보를 직접 수집하지 않는 방향은 맞다.

ShakeCheck가 버려야 할 것:

1. social graph만으로 결제 무결성을 보장할 수 없다.
2. 친구 그룹은 공모 집단이 될 수 있다.
3. BrightID는 payment finality나 bond/slashing을 제공하지 않는다.

평가:

BrightID는 ShakeCheck의 `person cluster` 추정에 보조 재료로 쓸 수 있다.  
하지만 결제 승인 핵심에는 들어오면 안 된다. 이유는 social graph는 느리고, 조작 가능하며, 금전적 공모가 붙으면 빠르게 약해지기 때문이다.

적절한 위치:

```text
BrightID-like graph:
  good for Sybil penalty multiplier
  bad for direct payment finality
```

---

## 8. FOAM Proof of Location 비교

공식 whitepaper 기준 상태:

- FOAM은 Ethereum 기반 proof-of-location/geospatial protocol을 목표로 했다.
- GPS에 의존하지 않는 radio beacon, Zone Anchor, Zone Authority, Verifier 구조를 제안했다.
- 위치 서비스 제공자는 stake를 걸고, 부정행위는 penalty 대상이 된다.
- whitepaper 자체도 dynamic Proof of Location 기능은 상당한 조건과 future dependency가 있음을 명시했다.

ShakeCheck와 같은 점:

| 항목 | FOAM | ShakeCheck |
|---|---|---|
| GPS 대체 | radio beacon network | RF/BLE/UWB/GPS consistency |
| 하드웨어 | Zone Anchor | optional anchor/stationary node |
| penalty | stake/slashing | bond/slashing/cap |
| 위치 증명 | location service | payment risk signal |

ShakeCheck가 가져와야 할 것:

1. GPS는 단독 증거가 될 수 없고, RF 기반 보조가 필요하다.
2. anchor가 보상을 받으려면 stake/slashing이 필요하다.
3. 위치 증명은 하드웨어 배치 문제이므로 bootstrap 비용이 크다.

ShakeCheck가 버려야 할 것:

1. 시작부터 전용 beacon 인프라를 요구하면 확산이 느리다.
2. 하드웨어 설치자가 권력자가 되면 탈중앙성이 약해진다.
3. 위치 서비스 시장으로만 가면 결제 프로토콜 차별점이 사라진다.

평가:

FOAM은 ShakeCheck의 장기 `anchor layer`에 참고할 가치가 있다.  
그러나 초기 MVP는 FOAM식 전용 인프라가 아니라 스마트폰/PC/상점 anchor 중심으로 시작해야 한다.

---

## 9. World ID 비교

공식 문서 기준 현재 상태:

- World ID는 privacy-preserving proof of personhood를 제공한다고 설명한다.
- biometric Orb verification은 높은 humanness assurance를 제공한다.
- World ID는 KYC가 아니며, identity나 previous actions를 공개하지 않는 방향을 지향한다.

ShakeCheck와 같은 점:

| 항목 | World ID | ShakeCheck |
|---|---|---|
| 목표 | unique human proof | 사람 근사 |
| 강도 | 매우 강한 biometric uniqueness | 약하지만 분산된 physical/social signal |
| privacy | ZK/익명 증명 지향 | 익명 cluster/로컬 proof 지향 |
| 인프라 | Orb/앱 | 개인 device/network |

ShakeCheck가 가져와야 할 것:

1. 강한 proof-of-personhood를 optional signal로 쓰면 Sybil 방어가 좋아진다.
2. ZK proof 기반 “내가 검증된 사람이다”는 유용하다.

ShakeCheck가 버려야 할 것:

1. Orb 같은 특정 하드웨어에 의존하면 중앙화 논란이 생긴다.
2. biometric은 privacy risk가 크고, ShakeCheck의 자발적/분산 철학과 충돌할 수 있다.
3. 모든 사용자에게 요구하면 adoption barrier가 높다.

평가:

World ID는 core가 아니라 optional boost로만 적합하다.

```text
If WorldIDVerified:
  SybilRisk -= small_or_medium_amount
But:
  ConsensusPower must not depend on WorldID alone
```

---

## 10. 학술 Proof-of-Location / wireless Sybil 방어 연구 비교

학술 연구의 공통 결론:

- wireless ad hoc network는 broadcast medium 특성 때문에 Sybil 공격에 취약하다.
- RSS, channel state, time-of-flight, ultrasound, neighbor witness, differential privacy 등을 조합할 수 있다.
- 단일 방식으로 모든 환경과 공격을 막는 방법은 없다.

ShakeCheck에 필요한 결론:

```text
I_devloc =
  w_gps * GPSConsistency
  + w_rf * RFContextConsistency
  + w_bt * BLEWitnessConsistency
  + w_uwb * UWBRangeProof
  + w_time * TimeCoherence
  - w_relay * RelayRisk
  - w_root * DeviceIntegrityRisk
```

중요한 점:

1. GPS는 힌트일 뿐이다.
2. BLE RSS만으로 거리 증명은 약하다.
3. UWB/time-of-flight는 강하지만 보급률 문제가 있다.
4. 여러 약한 신호를 합치고, 금액 한도를 낮추면 실용성이 생긴다.
5. 금액이 커질수록 물리 증명보다 보류, bond, PC Vault, settlement finality가 중요해진다.

평가:

학술 연구는 ShakeCheck가 “완전 무결”을 절대값으로 주장하면 안 된다는 근거다.  
대신 다음처럼 말해야 한다.

```text
For normal social environments:
  attack_expected_value < 0
  and false_accept_probability < threshold
  and loss_cap <= bounded_amount
```

즉, 무결성은 수학적 절대성이 아니라 `경제적으로 공격할 이유가 없는 상태`로 정의해야 한다.

---

## 11. 위치 기반 게임 비교

Pokemon GO류 게임에서 배울 점:

1. 사람은 보상보다 `탐색`, `희귀성`, `first discovery`, `near miss`에 더 오래 반응한다.
2. 정확한 위치를 공개하지 않고도 coarse hint로 이동을 유도할 수 있다.
3. spoofing 방어는 GPS 하나가 아니라 device integrity, 이동 속도, 센서, RF 환경, 서버 패턴 분석을 조합해야 한다.

ShakeCheck와 차이:

| 항목 | 위치 기반 게임 | ShakeCheck |
|---|---|---|
| 실패 비용 | 게임 밸런스 붕괴 | 금전 손실 |
| 운영 구조 | 중앙 서버가 판정 | 탈중앙/반중앙 구조 필요 |
| 위치 증명 | server-side anti-cheat | cryptographic proof + settlement |
| privacy | 게임사가 위치를 많이 봄 | 최소 공개 원칙 필요 |

평가:

게임 loop는 참고해야 하지만, 보안 모델은 그대로 가져오면 안 된다.  
ShakeCheck의 보물찾기 채굴은 결제 보안과 분리되어야 한다.

---

## 12. 비교 점수

아래 점수는 개발 착수 판단을 위한 정성 평가다. 5점이 ShakeCheck 목표에 가장 잘 맞는다.

평가식:

```text
Fit =
  0.20 * PhysicalProof
  + 0.20 * SybilResistance
  + 0.15 * MobileFeasibility
  + 0.15 * PaymentRelevance
  + 0.15 * DecentralizationFit
  + 0.10 * GameMiningFit
  + 0.05 * PQCompatibility
```

| 사례 | Physical | Sybil | Mobile | Payment | Decentral | Game | PQ | Fit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Helium | 5 | 3 | 1 | 1 | 3 | 3 | 2 | 2.85 |
| Nodle | 4 | 2 | 5 | 1 | 3 | 3 | 2 | 3.05 |
| XYO | 5 | 3 | 3 | 2 | 3 | 2 | 2 | 3.25 |
| Idena | 1 | 4 | 2 | 2 | 4 | 1 | 2 | 2.55 |
| BrightID | 1 | 4 | 4 | 1 | 3 | 1 | 2 | 2.55 |
| FOAM | 5 | 3 | 1 | 1 | 3 | 2 | 2 | 2.65 |
| World ID | 1 | 5 | 4 | 2 | 1 | 1 | 3 | 2.65 |
| PoL 연구 | 5 | 4 | 3 | 1 | 2 | 1 | 2 | 3.05 |
| ShakeCheck 목표 | 5 | 4 | 4 | 5 | 4 | 5 | 5 | 4.55 |

해석:

- 기존 사례 중 가장 가까운 것은 XYO, Nodle, Helium이다.
- Idena와 BrightID는 철학과 Sybil 방어에 가깝지만 물리 결제와는 거리가 있다.
- World ID는 Sybil 방어 강도는 높지만 ShakeCheck의 무중앙 개인 node 철학과 충돌한다.
- ShakeCheck의 목표 점수는 높지만, 이는 구현 난도가 높다는 뜻이기도 하다.

---

## 13. ShakeCheck의 진짜 차별점

기존 사례와 비교했을 때 ShakeCheck의 차별점은 다음이다.

| 차별점 | 기존 사례 | ShakeCheck |
|---|---|---|
| payment approval | 대부분 없음 | 핵심 기능 |
| handshake novelty decay | 일부 유사하지만 결제와 분리 | 핵심 risk 변수 |
| sender/receiver/witness 조합 | XYO에 유사 개념 | 결제 점수에 직접 반영 |
| 보류 결제 | 기존 DePIN과 무관 | 저밀도/1:1 거래의 핵심 |
| 게임형 채굴 | 일부 DePIN 보상 | treasure hunt 구조 |
| PQ 기본 보안 | 대부분 classical crypto | ML-DSA/ML-KEM 기반 설계 |
| 개인 PC 금고 | 대부분 없음 | 고액 결제 보안 보조 |
| 지속 채굴 | emission 중심 | fee sink + burn/lost 균형 |

핵심 차별식:

```text
Existing DePIN:
  PhysicalProof -> Reward

ShakeCheck:
  PhysicalProof
  -> NoveltyScore
  -> RiskScore
  -> PaymentState
  -> SettlementFinality
  -> RewardAllocation
```

이 차이는 크다.  
하지만 바로 그 이유 때문에 구현도 더 어렵다.

---

## 14. 가장 큰 위험

### 14.1 Ambient broadcasting 장비 활용의 한계

주변에 broadcasting되는 모든 장비를 쓰는 아이디어는 좋지만, 역할을 제한해야 한다.

| 역할 | 가능 | 이유 |
|---|---|---|
| 주변 밀도 추정 | 가능 | 익명 count/entropy로 충분 |
| spoofing 탐지 | 가능 | GPS와 RF 환경 불일치 확인 |
| novelty 보조 | 제한적 가능 | device fingerprint privacy 처리 필요 |
| witness | 불가능 | 동의와 서명이 없음 |
| 채굴 보상 대상 | 불가능 | 소유자 식별/동의 없음 |
| 결제 보증 | 불가능 | 재산권 침해 |

따라서 시스템 규칙은 이렇게 둬야 한다.

```text
UnsignedAmbientSignal can increase ContextScore.
UnsignedAmbientSignal cannot create Finality.
UnsignedAmbientSignal cannot receive Reward.
UnsignedAmbientSignal cannot slash anyone.
```

### 14.2 GPS/위성 신호의 한계

Starlink, GPS, GNSS 등은 다음에는 유용하다.

- 시간 기준
- coarse location hint
- broad region consistency
- network availability check

하지만 다음에는 부족하다.

- 근접 witness 증명
- 1:1 거래 무결성
- replay/relay 방어
- 사람 고유성

따라서 위성 신호는 anchor가 아니라 auxiliary signal이다.

```text
SatelliteSignal = ContextHint
SatelliteSignal != Witness
SatelliteSignal != Guarantor
SatelliteSignal != Finality
```

### 14.3 보증자 공모

보증자가 receiver와 공모하면 시스템이 무너질 수 있다.  
해결은 신뢰가 아니라 담보다.

```text
GuaranteeAllowed iff
  LockedBond_G >= RequiredBond(amount, risk)
  and Independence(G, receiver) >= threshold
  and EV_collusion < 0
```

말뿐인 보증자는 허용하면 안 된다.

### 14.4 대형 고정 node의 중앙화

고정 PC나 대형 operator는 유용하지만 consensus/mining/personhood power를 얻으면 안 된다.

```text
StationaryNodeReward != ProofOfPerson
StationaryNodeReward != WitnessMining
StationaryNodeReward != ConsensusDominance
```

---

## 15. 개발 착수 여부 판단

### 개발할 가치가 있는 이유

1. 기존 사례들이 각각 일부 가능성을 이미 증명했다.
2. Helium은 물리 RF reward가 실제 네트워크로 운영될 수 있음을 보였다.
3. Nodle은 스마트폰 기반 BLE DePIN이 가능함을 보였다.
4. XYO는 device handshake proof가 기술적으로 의미 있음을 보였다.
5. Idena/BrightID는 자본이 아니라 개인 고유성을 합의 정당성으로 삼으려는 시도가 가능함을 보였다.
6. ShakeCheck는 이들을 결제 승인과 게임형 채굴로 연결한다는 점에서 차별성이 있다.

### 바로 개발하면 안 되는 형태

1. L1 blockchain부터 만들기.
2. token emission부터 설계하기.
3. 모든 거래를 즉시 final로 처리하기.
4. ambient device를 동의 없이 witness로 쓰기.
5. GPS를 proof로 믿기.
6. 고정 node가 많을수록 더 큰 권력을 갖게 하기.

### 시작해야 하는 형태

```text
Phase A:
  지역 밀도 시뮬레이터
  novelty decay simulator
  Sybil/collusion simulator
  reward sink simulator

Phase B:
  BLE/Wi-Fi/UWB local proof prototype
  signed witness receipt
  ambient context entropy only

Phase C:
  payment state machine
  pending receipt
  capture/settlement
  PC Vault co-sign

Phase D:
  testnet economics
  reward caps
  fee controller
  attack tournament
```

---

## 16. 착수 게이트

개발을 시작하되, 다음 조건을 통과하지 못하면 public network로 가면 안 된다.

| Gate | 통과 기준 | 실패 시 |
|---|---|---|
| G1: 물리 proof | 일반 도시에서 `m_eff >= 3`이 80% 이상 | instant 결제 범위 축소 |
| G2: 저밀도 결제 | witness 부족 시 pending 결제가 UX상 이해 가능 | 저밀도 결제는 지원하지 않음 |
| G3: Sybil 비용 | 가짜 quorum 비용이 기대 이익보다 큼 | reward cap 강화 |
| G4: clique 감쇠 | 반복 clique 보상이 0에 수렴 | mining reward 재설계 |
| G5: privacy | ambient signal이 개인 추적 수단이 되지 않음 | ambient 사용 축소 |
| G6: PQ overhead | PQ signature/receipt를 local+batch로 처리 가능 | hybrid signature로 시작 |
| G7: 100년 경제 | fee sink로 maintenance mining budget 확보 | emission 정책 재설계 |

---

## 17. 최종 가치 판단

판정:

```text
Research 가치: 높음
Prototype 가치: 높음
바로 코인 발행 가치: 낮음
바로 결제망 출시 가치: 낮음
시뮬레이터와 로컬 proof 개발 가치: 높음
```

ShakeCheck는 기존 사례의 단순 변형이 아니다.  
특히 `handshake novelty를 결제 risk score와 채굴 reward에 연결`하는 부분은 충분히 새롭다.

하지만 성공 조건은 엄격하다.

1. 결제와 채굴을 분리해야 한다.
2. witness와 guarantor를 분리해야 한다.
3. ambient signal은 보조 context로만 써야 한다.
4. 저밀도 지역은 즉시 final이 아니라 pending settlement로 처리해야 한다.
5. 고정 node는 보조 인프라이지 권력자가 아니어야 한다.
6. token emission은 수수료 sink와 burn/lost를 통해 장기 유지되어야 한다.
7. 모든 고액 거래는 PC Vault, 보증 bond, settlement finality를 요구해야 한다.

최종 결론:

```text
ShakeCheck 개발은 시작할 가치가 있다.
단, 첫 산출물은 coin이 아니라 simulator와 local proof prototype이어야 한다.
```

---

## 18. 참고 자료

- [Helium Proof-of-Coverage 공식 문서](https://docs.helium.com/iot/proof-of-coverage)
- [Helium Solana Migration 공식 문서](https://docs.helium.com/solana/migration/)
- [Helium Rewards Oracles 공식 문서](https://docs.helium.com/oracles/rewards-oracles/)
- [Nodle Introduction 공식 문서](https://docs.nodle.com/introduction)
- [Nodle on zkSync Era 공식 문서](https://docs.nodle.com/nodle-on-zksync-era)
- [Nodle Smart Missions / Proof of Connectivity 공식 문서](https://docs.nodle.com/smart-missions)
- [Idena 공식 사이트](https://www.idena.io/)
- [BrightID 공식 FAQ](https://www.brightid.org/faq/)
- [XYO Bound Witness 공식 문서](https://docs.xyo.network/xyo-layer-one/xyo-layer-one-features/bound-witness)
- [XYO Proof of Origin 공식 문서](https://docs.xyo.network/about-xyo/proprietary-technologies-and-solutions/proof-of-origin)
- [XYO Bound Witness Trees and Rollups 공식 문서](https://docs.xyo.network/xyo-layer-one/xyo-layer-one-features/rollups/comparing-bound-witness-trees-and-rollups)
- [FOAM Whitepaper](https://foam.space/publicAssets/FOAM_Whitepaper_May2018.pdf)
- [World ID Core Concepts 공식 문서](https://docs.world.org/world-id/concepts)
- [NIST FIPS 203 ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)
- [NIST FIPS 204 ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)
- [Survey on Sybil Attack Defense Mechanisms in Wireless Ad Hoc Networks](https://www.sciencedirect.com/science/article/pii/S1084804518302303)
- [Sybil Attack-Resistant Blockchain-Based Proof-of-Location Mechanism with Privacy Protection in VANET](https://www.mdpi.com/1424-8220/24/24/8140)
- [QuietPlace: An Ultrasound-Based Proof of Location Protocol with Strong Identities](https://www.mdpi.com/2571-5577/3/2/19)
