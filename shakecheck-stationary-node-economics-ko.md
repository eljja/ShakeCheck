# ShakeCheck 고정형 PC 수익 구조

작성일: 2026-05-06  
대상: Windows PC, macOS PC, 고정형 서버, 홈서버, 사무실 장비
관련 문서:
- `shakecheck-personal-pc-vault-ko.md`
- `shakecheck-scaled-stationary-operator-ko.md`

## 1. 결론

움직이지 않는 PC는 `새로운 사람-장소 Shake`를 직접 채굴하기 어렵다.  
하지만 ShakeCheck 네트워크가 안정적으로 작동하려면 고정형 장비가 반드시 필요하다.

따라서 고정형 PC 수익은 `Proof-of-Shake 채굴`이 아니라 `Stationary Service Reward`로 분리해야 한다.

핵심 정의:

> 모바일 기기는 새로운 물리적 링크를 만들고, 고정형 PC는 그 링크를 검증·정산·저장·전파·난수화·지역 anchor로 보조한다.

## 2. 고정형 PC가 할 수 있는 역할

| 역할 | 설명 | 수익원 |
| --- | --- | --- |
| Settlement Node | 거래 batch 검증, nonce/hold 확인 | SettlementSecurity 수수료 |
| Proof Verifier | Proof-of-Shake 검증, 중복/공모 탐지 | MiningPool 일부 |
| Storage Node | 압축 증거, dispute proof, history 저장 | storage reward |
| Randomness Node | epoch seed/VRF 참여 | randomness reward |
| Relay Node | 저지연 전파, 저밀도 지역 백홀 보조 | relay reward |
| Home/Shop Anchor | 특정 장소의 고정 witness anchor | anchor reward |
| Watchtower | 이중지불, 보류 거래 만료, fraud 감시 | watchtower reward |

중요:

- 고정형 PC는 사람 이동 채굴 보상을 가져가면 안 된다.
- 고정형 PC는 `네트워크 서비스 수수료`를 받아야 한다.
- 보상은 실제 서비스 품질 증명에 비례해야 한다.
- 개인 PC Vault 자산은 Stationary Node 보증금으로 자동 사용되면 안 된다.

## 3. 수수료 풀 구조 수정

기존 거래 수수료 분배:

```text
Fee_tx =
  MiningPool_tx
  + Burn_tx
  + Reserve_tx
  + SettlementSecurity_tx
```

고정형 PC를 포함한 권장 v1:

| 항목 | 비율 | 대상 |
| --- | ---: | --- |
| `MobileMiningPool` | 40% | Proof-of-Shake 이동 채굴자/목격자 |
| `StationaryServicePool` | 20% | PC node, verifier, storage, relay |
| `Burn` | 25% | 공급 sink |
| `Reserve` | 10% | 분쟁/보험/운영 |
| `ProtocolSecurity` | 5% | committee/정산 보안 |

이렇게 하면 움직이는 사람의 게임형 채굴도 유지되고, 움직이지 않는 PC도 네트워크 공공재를 제공하며 수익을 낼 수 있다.

## 4. Stationary Node 보상식

고정형 노드의 보상은 제공한 서비스 점수에 비례한다.

```text
Reward_node_epoch =
  StationaryServicePool_epoch
  * ServiceScore_node
  / Σ ServiceScore_all
```

서비스 점수:

```text
ServiceScore =
  w_u * UptimeScore
  + w_v * VerificationScore
  + w_s * StorageScore
  + w_r * RelayScore
  + w_q * QualityScore
  + w_a * AnchorScore
```

초기 가중치:

| 항목 | 가중치 |
| --- | ---: |
| `UptimeScore` | 20% |
| `VerificationScore` | 25% |
| `StorageScore` | 15% |
| `RelayScore` | 15% |
| `QualityScore` | 15% |
| `AnchorScore` | 10% |

단, 역할별로 해당 없는 항목은 0으로 둔다.

## 5. 역할별 증명 방식

### 5.1 Settlement Node

하는 일:

- batch 거래 검증
- nonce 중복 탐지
- sender hold 유효성 확인
- Level 3/4 보류 거래 상태 전이

증명:

```text
SettlementProof = {
  batch_root,
  checked_nonce_count,
  hold_check_count,
  invalid_tx_found,
  signature
}
```

보상:

- 처리한 유효 거래 수
- 찾아낸 invalid 거래
- 빠른 finality 제공

### 5.2 Proof Verifier

하는 일:

- Proof-of-Shake 검증
- radio transcript digest 확인
- duplicate shake 탐지
- clique farming 탐지

증명:

```text
VerificationProof = {
  challenge_id,
  proof_hash,
  verdict,
  verifier_signature
}
```

보상:

- 다수 verifier와 verdict 일치
- 잘못된 proof 발견
- 높은 난이도 proof 검증

### 5.3 Storage Node

하는 일:

- dispute용 증거 보관
- 압축 settlement history 저장
- challenge/VRF history 저장

증명:

```text
ProofOfRetrievability(node, data_challenge)
```

보상:

- 저장 용량
- 검색 성공률
- 장기 보관 기간

### 5.4 Randomness Node

하는 일:

- epoch seed 생성을 위한 VRF 참여
- delayed reveal entropy 제공

증명:

```text
VRFProof = VRF(node_secret, epoch_context)
```

보상:

- 정시 제출
- 검증 가능한 난수
- commit/reveal 실패율 낮음

주의:

- 난수 노드가 소수화되면 챌린지 조작 위험이 생긴다.
- 따라서 randomness reward는 상한을 두고 다수 참여를 유도한다.

### 5.5 Relay Node

하는 일:

- 거래/Proof-of-Shake 빠른 전파
- 저밀도 지역 백홀 보조
- mobile node가 약한 연결에서 proof 제출 가능하게 함

증명:

```text
RelayReceipt = {
  message_hash,
  first_seen_time,
  delivered_to_peers,
  peer_signatures
}
```

보상:

- 지연 시간
- 전달 성공률
- 저밀도/저연결성 지역 보조

### 5.6 Home/Shop Anchor

고정형 PC가 가장 ShakeCheck다운 수익을 낼 수 있는 역할이다.

예:

- 카페 PC
- 상점 POS 옆 Mac mini
- 집/사무실의 항상 켜진 장비
- 마을 회관/캠퍼스/터미널 노드

하는 일:

- 주변 모바일 Shake의 고정 anchor
- Level 2 Assisted Instant 지원
- 저밀도 지역 witness 부족 완화

증명:

```text
AnchorAttestation = {
  anchor_id,
  coarse_location_commitment,
  time_slot,
  observed_shake_hashes,
  anchor_signature
}
```

Privacy:

- 원시 위치를 공개하지 않는다.
- anchor는 사전에 등록된 장소 범위만 증명한다.
- 개인 이동 경로를 추적하지 않는다.

## 6. 고정형 PC 수익 한도

고정형 PC가 지나치게 돈을 많이 벌면 Bitcoin식 중앙화가 반복된다.  
따라서 보상 상한이 필요하다.

노드별 일일 상한:

```text
Reward_node_day <= R_stationary_node_day
```

소유자 cluster별 상한:

```text
Reward_owner_cluster_day <= R_stationary_cluster_day
```

지역별 상한:

```text
Reward_cell_stationary_epoch <= R_stationary_cell_epoch
```

초기 권장값:

| 항목 | 시작값 |
| --- | ---: |
| 일반 PC 일일 최대 | `1~5 V` |
| 고품질 anchor 일일 최대 | `5~20 V` |
| owner cluster 일일 최대 | `20~50 V` |
| cell stationary pool 상한 | 해당 cell epoch 예산의 `20~40%` |

해석:

- 일반 가정용 PC는 소소한 수익
- 상점/거점 anchor는 더 높은 수익
- 대규모 서버 농장은 상한 때문에 독식 불가

## 7. 보증금과 slashing

고정형 PC는 네트워크 상태에 영향을 주므로 일부 역할에는 보증금이 필요하다.

| 역할 | 보증금 필요 | 이유 |
| --- | --- | --- |
| Storage Node | 낮음 | 데이터 미제공 방지 |
| Relay Node | 낮음 | spam/허위 relay 방지 |
| Verifier | 중간 | 허위 verdict 방지 |
| Randomness Node | 중간 | seed 조작/미제출 방지 |
| Settlement Node | 높음 | 잘못된 상태 전이 방지 |
| Anchor | 중간~높음 | 허위 장소/시간 증명 방지 |

slashing 조건:

- 허위 서명
- 반복 미제출
- 조작된 randomness
- 허위 anchor attestation
- 같은 소유자의 Sybil node farming

## 8. PC가 움직임 채굴을 대체하지 못하게 하는 규칙

고정형 PC는 움직임 채굴 보상을 직접 가져가면 안 된다.

금지:

- 고정형 PC가 가짜 mobile Shake를 생성
- 한 장소에서 반복 clique mining
- 다수 VM을 띄워 node 수 부풀리기
- relay/storage만으로 MobileMiningPool 수령

방어:

```text
StationaryReward != MobileMiningReward
```

```text
StationaryNode requires ServiceProof
MobileMining requires ProofOfShake
```

즉:

- 움직인 사람은 `새로운 링크 생성`으로 보상
- 고정형 PC는 `네트워크 서비스 제공`으로 보상

## 9. 사용자 증가와 PC 수익 지속성

거래량이 늘면 StationaryServicePool도 선형 증가한다.

기존 가정:

- 사용자 1명당 하루 거래 1건
- 평균 거래액 10 V
- 수수료 0.3% + 0.01 V
- 수수료 중 20%를 StationaryServicePool로 배정

연간 StationaryServicePool:

| 활성 사용자 | 연 수수료 풀 | StationaryServicePool 20% |
| ---: | ---: | ---: |
| 10,000 | 146,000 V | 29,200 V |
| 100,000 | 1,460,000 V | 292,000 V |
| 1,000,000 | 14,600,000 V | 2,920,000 V |
| 10,000,000 | 146,000,000 V | 29,200,000 V |

해석:

- 거래량이 커질수록 고정형 PC 보상 풀도 커진다.
- 하지만 node cap이 있으므로 대형 서버 농장이 독식하지 못한다.
- 수익은 네트워크 유용성과 연결된다.

## 10. Privacy 조건

고정형 PC는 privacy 위험이 크다. 항상 켜져 있고 특정 장소에 있기 때문이다.

필수 조건:

1. 개인의 원시 위치 로그 저장 금지
2. coarse cell commitment만 저장
3. raw radio transcript는 해시 또는 암호화된 dispute package로만 보관
4. anchor는 사전에 공개된 장소 범위에서만 활동
5. 사용자의 이동 경로를 재구성할 수 없도록 retention 제한

보관 정책:

| 데이터 | 기본 보관 |
| --- | ---: |
| proof hash | 장기 |
| coarse cell/time | 중기 |
| encrypted dispute package | 만료 후 삭제 |
| raw radio data | 기본 저장 금지 |

## 11. 최종 설계 제안

고정형 Windows/Mac PC가 수익을 내는 합리적인 방식은 아래다.

1. `Stationary Node` 앱 설치
2. 역할 선택: verifier, storage, relay, randomness, anchor
3. 역할별 보증금 또는 평판 조건 충족
4. 실제 서비스 proof 제출
5. StationaryServicePool에서 점수 비례 보상

제품 관점:

- 일반 사용자는 “PC를 켜두면 네트워크 검증 보상”을 받는다.
- 상점은 “local anchor”가 되어 더 큰 보상을 받는다.
- 홈서버 사용자는 storage/relay/randomness로 보상받는다.
- 대형 서버 농장은 보상 상한과 owner cluster cap으로 제한된다.
- 대규모 고정 인프라 사업자는 이 역할을 거대화한 `Scaled Stationary Node`로 볼 수 있지만, 고객 자산 수탁 때문에 별도 proof-of-reserves와 자산 분리 조건이 필요하다.

## 12. 최종 결론

움직이지 않는 PC도 ShakeCheck에서 수익을 낼 수 있다.  
다만 그 수익은 `새로운 Shake 채굴`이 아니라 `네트워크 서비스 보상`이어야 한다.

정리:

```text
Mobile device -> Proof-of-Shake mining
Stationary PC -> Proof-of-Service reward
Shop/Home hub -> Anchor reward
```

이 분리를 유지하면:

- 움직이는 게임형 채굴은 유지된다.
- 고정형 장비도 참여할 수 있다.
- 정산/검증/저장/relay 품질이 좋아진다.
- 계산량 경쟁으로 중앙화되는 문제를 줄일 수 있다.

## 13. 다음 구현 항목

1. Stationary Node role registry
2. ServiceProof 메시지 구조
3. StationaryServicePool 회계
4. node/owner/cell 보상 cap
5. anchor privacy policy
6. slashing 규칙
7. Windows/macOS node 앱 요구사항
