# ShakeCheck Privacy-Preserving 인증 계층

작성일: 2026-05-07  
목적: ShakeCheck가 결제뿐 아니라 개인별 인증, 계정 복구, 봇/Sybil 방지, 고액 행위 확인에 쓰일 때 `기기`, `서명 키`, `무선 신호`, `위치/시간 패턴`, `주변 witness`, `사회적 연결`, `행동 연속성`이 역해석 가능한 형태로 저장·전송되지 않도록 설계한다.

핵심 원칙:

```text
Raw personal context must never become public protocol data.
```

즉, ShakeCheck는 사람의 원본 생활 데이터를 모으는 시스템이 아니다.  
각 기기는 자기 로컬에서 민감 정보를 해석하고, 외부에는 `검증 가능한 점수`, `일회성 증명`, `재사용 방지 nullifier`, `commitment`만 제공해야 한다.

---

## 1. 용어 정리: 암호화보다 더 필요한 것

사용자가 말한 “역해석 불가능한 암호화”는 보통 세 가지를 나눠야 한다.

| 방식 | 설명 | ShakeCheck 사용 |
|---|---|---|
| Encryption | 키가 있으면 복호화 가능 | 로컬 백업, 개인 vault 저장에만 사용 |
| Hash | 일방향 요약값 | 단순 hash는 dictionary attack 위험 |
| Commitment | salt/nonce/domain을 넣은 일방향 약속값 | 기본 저장 단위 |
| ZK proof | 원본을 공개하지 않고 조건 만족만 증명 | 인증/결제/복구의 핵심 |
| Nullifier | 같은 원본의 중복 사용만 탐지 | Sybil/replay 방지 |
| Differential privacy | 통계 공개 시 개인 기여 숨김 | 네트워크 통계에 사용 |

중요:

```text
Hash(location) is not private enough.
Hash(MAC address) is not private enough.
Hash(social graph) is not private enough.
```

위 값들은 후보 공간이 작거나 반복성이 강하기 때문에 brute force 또는 linkage attack이 가능하다.  
따라서 반드시 `secret salt`, `epoch`, `purpose domain`, `coarse bucket`, `nonce`를 함께 써야 한다.

---

## 2. Privacy 불변조건

ShakeCheck 인증 계층은 다음 조건을 절대 깨면 안 된다.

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

각 조건의 의미:

| 조건 | 의미 |
|---|---|
| RawSignalNeverLeavesDevice | 원본 무선 신호, 위치, 사회 그래프는 device 밖으로 나가지 않음 |
| NoGlobalStableIdentifier | 전 세계 어디서나 같은 ID로 추적되는 값 금지 |
| NoPlainLocationHistory | 위치/시간 기록을 평문 또는 복호화 가능 형태로 중앙 저장 금지 |
| NoPlainSocialGraph | 친구/가족/주변인 관계를 원본 그래프로 공개 금지 |
| PurposeBoundCommitment | 결제용 commitment와 로그인용 commitment를 분리 |
| EpochRotation | 일정 시간마다 pseudonym과 commitment domain 변경 |
| KAnonymityGate | 익명 집합이 너무 작으면 proof 공개 금지 |
| UserConsentForActiveWitness | witness는 능동 동의와 서명 없이는 witness가 될 수 없음 |
| ProofRevealsOnlyPredicate | 외부에는 “조건 만족”만 보이고 원본은 숨김 |

---

## 3. 기본 데이터 처리 구조

```mermaid
flowchart LR
  A["Raw local signals<br/>device, RF, location, behavior"] --> B["Local feature extraction"]
  B --> C["Private score engine"]
  C --> D["Commitments / nullifiers"]
  C --> E["ZK predicate proof"]
  D --> F["Verifier / settlement layer"]
  E --> F
  A -. "never uploaded" .-> X["Prohibited"]
```

외부 verifier는 다음만 확인한다.

```text
Verify(
  proof,
  commitments,
  nullifiers,
  public_policy
) -> true/false
```

외부 verifier가 알면 안 되는 것:

- 정확한 위치
- 정확한 이동 경로
- 주변 장비 목록
- 주변인의 실제 신원
- social graph 원본
- 기기 serial/MAC/advertising ID
- 행동 패턴 원본

---

## 4. 공통 commitment 형식

모든 민감 feature는 아래처럼 purpose-bound commitment로 바꾼다.

```text
C_x =
  H(
    "ShakeCheck" ||
    purpose_domain ||
    epoch_id ||
    local_secret ||
    quantize(x) ||
    nonce
  )
```

변수:

| 변수 | 의미 |
|---|---|
| purpose_domain | login, payment, recovery, mining, witness 등 용도 |
| epoch_id | 시간 회전 단위 |
| local_secret | device 내부 secret, 외부 공개 금지 |
| quantize(x) | 원본이 아니라 bucketized feature |
| nonce | replay와 dictionary attack 방지 |

왜 purpose domain이 필요한가:

```text
C_location_for_login != C_location_for_payment
```

같은 원본이라도 용도별 commitment가 달라야 서비스 간 추적이 어렵다.

---

## 5. 기기 정보 보호

원본으로 저장하면 안 되는 것:

- device serial
- IMEI
- MAC address
- advertising ID
- OS account ID
- hardware fingerprint 원본

허용되는 것:

```text
DeviceContinuityProof =
  ZKProof(
    I know a device key k_d
    that belongs to account cluster commitment C_cluster
    and k_d has not been revoked
    and device risk score <= threshold
  )
```

회전 pseudonym:

```text
pid_d(epoch, cell, purpose) =
  HMAC(
    k_d_rotating,
    purpose || epoch || coarse_cell
  )
```

규칙:

1. `pid_d`는 epoch가 바뀌면 바뀐다.
2. 지역 cell이 바뀌면 바뀐다.
3. 결제용 pid와 로그인용 pid는 다르다.
4. protocol 전체에서 영구 device ID를 쓰지 않는다.

---

## 6. 서명 키 보호

서명 키는 privacy보다 security에 더 가깝지만, 둘 다 중요하다.

기본 구조:

| 키 | 용도 | 공개 범위 |
|---|---|---|
| Account root key | 장기 account recovery root | 직접 사용 최소화 |
| Device key | device별 인증 | rotating certificate로 간접 공개 |
| Session key | Shake/witness 세션 | 단기 |
| Recovery key share | 복구 quorum | 분산 보관 |

권장:

```text
RootKey signs DeviceCapabilityCommitment
DeviceKey signs SessionEphemeralKey
SessionKey signs LocalShakeReceipt
```

PQ 기준:

- 장기 계정 서명: ML-DSA 계열
- 세션/근접 채널 수립: ML-KEM 또는 hybrid KEM
- 초기 MVP에서는 성능 때문에 classical+PQ hybrid 가능

중요:

```text
PublicKeyReuseAcrossPurposes = tracking risk
```

따라서 공개키도 용도별 certificate 또는 rotating public identity로 감싸야 한다.

---

## 7. 무선 신호 보호

무선 신호 원본은 매우 민감하다.  
주변 Wi-Fi SSID, BSSID, BLE advertisement, RSSI 패턴은 사실상 위치 지문이 될 수 있다.

금지:

- 주변 MAC/BSSID 평문 업로드
- BLE beacon ID 평문 업로드
- RSSI time series 원본 업로드
- SSID 목록 업로드
- 주변 장비의 stable hash 업로드

허용:

```text
RFContextScore =
  local_entropy_score
  + local_change_score
  + local_density_bucket
  + local_consistency_score
```

공개 가능한 증명:

```text
ZKProof:
  RFContextScore >= theta_rf
  and RFContext was computed from at least n distinct observations
  and observations are within time window T
  and no raw identifier is revealed
```

ambient broadcasting 장비 처리:

```text
UnsignedAmbientSignal:
  may increase RFContextScore
  may help spoofing detection
  cannot become witness
  cannot receive reward
  cannot create identity
```

---

## 8. 위치/시간 패턴 보호

위치/시간 패턴은 개인 재식별 위험이 가장 크다.  
따라서 원본 좌표와 timestamp를 외부에 보내면 안 된다.

기본 변환:

```text
coarse_cell = Geohash(lat, lon, precision_by_risk)
time_bucket = floor(timestamp / bucket_size)

C_devloc =
  H(
    "devloc" ||
    purpose ||
    epoch ||
    local_secret ||
    coarse_cell ||
    time_bucket ||
    nonce
  )
```

금액/위험별 정밀도:

| 용도 | 위치 정밀도 | 시간 정밀도 | 외부 공개 |
|---|---:|---:|---|
| 일반 로그인 | 넓은 cell | 30~120분 bucket | 조건 만족만 |
| 소액 결제 | 중간 cell | 5~15분 bucket | witness와 shared proof |
| 고액 결제 | 더 강한 local proof | 1~5분 bucket | settlement proof, 원본 비공개 |
| 채굴 | challenge cell | challenge window | k-anonymity 충족 시 coarse hint |

중요:

```text
LocationHistory must remain local.
Only risk predicates may leave the device.
```

---

## 9. 주변 witness 보호

witness는 자동 보증자가 아니다.  
witness는 “내가 이 event를 봤고, 내 책임 범위는 이 서명된 관측 사실뿐이다”를 증명한다.

witness receipt:

```text
WitnessReceipt =
  Sign_w_session(
    event_commitment,
    proximity_predicate_commitment,
    time_bucket,
    witness_nullifier,
    consent_flag,
    policy_version
  )
```

외부에 공개하면 안 되는 것:

- witness의 실제 신원
- witness의 장기 public key
- witness의 위치 기록
- witness가 누구와 자주 만나는지

공개되는 것:

```text
ZKProof:
  witness has valid participation credential
  witness is not same person cluster as sender/receiver above risk threshold
  witness has not reused same nullifier
  witness signed this event
```

nullifier:

```text
nullifier_w =
  H(
    "witness-nullifier" ||
    witness_secret ||
    event_id ||
    epoch
  )
```

목적:

- 같은 witness가 같은 event에 여러 번 참여하는 것 방지
- witness 정체는 숨김
- 반복 공모 패턴은 통계적으로만 탐지

---

## 10. 사회적 연결 보호

사회적 연결은 가장 위험한 데이터 중 하나다.  
친구/가족/직장/거주지 관계를 원본 graph로 저장하면 ShakeCheck는 감시 시스템이 된다.

금지:

- plain social graph 저장
- “A는 B의 친구” 같은 edge 공개
- 가족/직장/공동 거주 추정값 공개
- global social rank 공개

허용:

```text
SocialIndependenceProof =
  ZKProof(
    sender_cluster != receiver_cluster
    and witness_cluster_i != sender_cluster
    and witness_cluster_i != receiver_cluster
    and pairwise_collusion_score <= threshold
  )
```

가능한 구현:

| 방법 | 용도 |
|---|---|
| Private Set Intersection | 두 사용자의 관계 중복 여부를 원본 공개 없이 확인 |
| ZK membership proof | 어떤 신뢰 그룹에 속함만 증명 |
| Pairwise nullifier | 같은 쌍의 반복 사용만 탐지 |
| Local graph scoring | 원본 graph는 device 또는 user-controlled vault에만 저장 |

핵심:

```text
The protocol should know that two parties are probably independent.
The protocol should not know why they are independent.
```

---

## 11. 행동 연속성 보호

행동 연속성은 인증에는 유용하지만 privacy에는 위험하다.  
걸음 패턴, 이동 시간, 결제 습관, 접속 시간은 모두 개인 fingerprint가 될 수 있다.

원칙:

```text
Behavior model runs locally.
Only anomaly score bucket is exported.
```

예:

```text
BehaviorContinuityBucket =
  bucket(
    local_model_score(
      device_usage,
      movement_consistency,
      transaction_rhythm,
      recovery_history
    )
  )
```

외부 증명:

```text
ZKProof:
  BehaviorContinuityBucket >= required_bucket
  and model_version is approved
  and inputs are recent enough
```

금지:

- raw app usage
- raw movement traces
- exact transaction rhythm
- exact social interaction frequency

---

## 12. 인증 점수 모델

ShakeCheck 인증은 identity를 공개하지 않고 다음 score predicate만 증명한다.

```text
AuthConfidence =
  w_dev * DeviceContinuity
  + w_key * KeyContinuity
  + w_rf * RFContextContinuity
  + w_loc * DevLocConsistency
  + w_wit * WitnessContinuity
  + w_soc * SocialIndependence
  + w_beh * BehaviorContinuity
  - w_theft * TheftRisk
  - w_sybil * SybilRisk
  - w_link * LinkabilityRisk
```

외부 verifier가 받는 것은 원본 feature가 아니라 아래 명제다.

```text
ZKProof:
  AuthConfidence >= Θ_auth(action, risk)
```

행위별 threshold:

| 행위 | threshold | 추가 조건 |
|---|---:|---|
| 일반 로그인 | 낮음 | device continuity 중심 |
| 새 기기 등록 | 중간 | 기존 기기 또는 recovery quorum |
| 계정 복구 | 높음 | social/recovery witness + delay |
| 소액 결제 | 중간 | local witness 또는 pending |
| 고액 결제 | 매우 높음 | PC Vault, 보류, settlement finality |
| 채굴 보상 | 중간 | novelty + anti-farm, identity 원본 불필요 |

---

## 13. 인증과 결제의 분리

인증 점수가 높다고 결제가 final이 되는 것은 아니다.

```text
AuthValid != PaymentFinal
```

정확한 관계:

```text
PaymentAllowed(tx) iff
  AuthConfidence >= Θ_auth(tx)
  and BalanceHeld(tx)
  and RiskScore(tx) <= R_max
  and SettlementPolicy(tx) satisfied
```

즉:

- 인증은 “사용자가 평소 맥락 안에 있다”를 말한다.
- 결제는 “돈이 안전하게 이동해도 된다”를 말한다.
- 고액에서는 인증이 강해도 보류/정산이 필요하다.

---

## 14. 공격 모델

### 14.1 Dictionary attack

위치, MAC, SSID는 후보 공간이 작아 단순 hash가 깨질 수 있다.

방어:

```text
C = H(secret || domain || epoch || quantized_value || nonce)
```

### 14.2 Linkage attack

여러 서비스에서 같은 commitment를 쓰면 추적된다.

방어:

```text
Commitment(domain=A) != Commitment(domain=B)
```

### 14.3 Small anonymity set

농어촌이나 심야에는 coarse cell이라도 개인이 드러날 수 있다.

방어:

```text
PublishProof only if k_anonymity(cell, time) >= k_min
```

### 14.4 Colluding witness deanonymization

주변 witness가 서로 정보를 합치면 사용자를 추적할 수 있다.

방어:

- witness는 event별 session key만 사용
- receipt에는 장기 ID 금지
- 반복 pairwise pattern은 protocol이 감쇠하되, 원본 관계는 공개하지 않음

### 14.5 Server-side accumulation

검증 서버가 수년간 proof metadata를 모으면 재식별할 수 있다.

방어:

- proof metadata 최소화
- epoch별 unlinkable nullifier
- 오래된 off-chain proof 폐기
- public chain에는 root/hash만 보관

---

## 15. 저장 정책

| 데이터 | 저장 위치 | 저장 기간 | 공개 여부 |
|---|---|---:|---|
| 원본 RF 신호 | device local | 짧게, 예: 24~72시간 | 비공개 |
| 원본 위치 기록 | device local 또는 user vault | 사용자 설정 | 비공개 |
| social graph 원본 | user vault/local | 사용자 설정 | 비공개 |
| 행동 모델 입력 | device local | 짧게 또는 rolling | 비공개 |
| commitment | local + settlement proof | 필요 기간 | 공개 가능 |
| nullifier | settlement layer | replay 방지 기간 | 공개 가능 |
| ZK proof | verifier/settlement | 정책상 필요 기간 | 공개 가능 |
| batch root | settlement layer | 장기 | 공개 가능 |

장기 chain에 남겨도 되는 것:

```text
batch_root
nullifier_set_root
policy_version
settlement_result
```

장기 chain에 남기면 안 되는 것:

```text
raw_location
raw_rf
raw_social_edge
stable_device_id
stable_witness_id
behavior_trace
```

---

## 16. MVP에서 구현할 최소 privacy 기능

초기 prototype부터 반드시 들어가야 하는 것:

1. 원본 RF/위치/사회 그래프 업로드 금지.
2. epoch별 rotating device pseudonym.
3. purpose-bound commitment.
4. witness session key.
5. transaction/auth nullifier.
6. local-only risk score.
7. coarse cell/time bucket.
8. k-anonymity 미달 시 proof 공개 금지 또는 더 거친 bucket 사용.

초기에는 어려워서 후속으로 둘 수 있는 것:

1. full ZK AuthConfidence proof.
2. private set intersection 기반 social independence.
3. differential privacy network statistics.
4. advanced RF fingerprint ZK proof.
5. post-quantum ZK-friendly signature 최적화.

---

## 17. 최종 판단

사용자의 요구는 타당하다.  
ShakeCheck가 개인 인증 layer가 되려면 privacy는 부가 기능이 아니라 core consensus rule이어야 한다.

정확한 결론:

```text
ShakeCheck should not prove who you are by exposing your life.
ShakeCheck should prove that your current action is consistent with your private life context,
without revealing that context.
```

따라서 ShakeCheck 인증의 목표는 다음이다.

```text
원본 개인 정보 비공개
+ 맥락 일관성 증명
+ Sybil 비용 증가
+ 도난/피싱 위험 감소
+ 결제/복구/로그인에 쓸 수 있는 privacy-preserving confidence
```

이 조건을 지키지 못하면 ShakeCheck는 탈중앙 인증망이 아니라 감시 인프라가 된다.  
반대로 이 조건을 지키면, ShakeCheck는 결제 코인보다 더 넓은 `privacy-preserving physical-social authentication layer`가 될 수 있다.
