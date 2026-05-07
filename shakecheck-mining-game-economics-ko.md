# ShakeCheck 채굴과 게임 경제 메커니즘

작성일: 2026-05-06  
관련 문서:
- `shakecheck-feasibility-memo-ko.md`
- `shakecheck-integrity-conditions-ko.md`
- `shakecheck-guarantor-witness-credit-ko.md`
- `shakecheck-stationary-node-economics-ko.md`

## 1. 결론 요약

ShakeCheck의 채굴은 `계산 문제를 푸는 것`이 아니라 `네트워크가 무작위로 제안한 새로운 사람-장소-시간 링크를 실제 세계에서 만들어내고 증명하는 것`이어야 한다.

핵심 문장:

> ShakeCheck mining = 예측 불가능한 랜덤 챌린지가 요구하는 새로운 독립 cluster 간 handshake를 실제 물리 세계에서 만들고, 주변 목격자가 이를 증명하면 보상을 받는 구조

채굴은 결제와 같은 증거를 쓰지만 목적이 다르다.

| 구분 | 목적 | 보상 |
| --- | --- | --- |
| 결제 check | 돈을 안전하게 이동 | 수수료/검증 보상 |
| 채굴 Shake | 새로운 사회적/물리적 링크 생성 | 신규 발행 보상 |

따라서 채굴 보상은 `거래 금액`이 아니라 `신규성`, `독립성`, `희소 지역성`, `목격 품질`, `랜덤 챌린지 난이도`에서 나와야 한다.

## 2. 현재 구현된 이론 기준

현재 문서들에 이미 있는 채굴 기반은 다음이다.

1. 신규성 함수

```text
M_ij(t) = Σ_k exp(-(t - t_k) / τ_m)
N_ij(t) = exp(-α M_ij(t))
```

2. 같은 사람/같은 기기군 감쇠

```text
N'_ij(t) = N_ij(t) * I_ij^β
```

3. witness 기여도

```text
q_w = min(N'_ws, N'_wr) * D_w * L_w * U_w
```

4. 반복 clique 보상 감쇠

```text
R'_tx = R_tx * exp(-μ C_tx(t))
```

이 네 가지는 채굴에도 그대로 쓴다.  
다만 채굴은 결제 거래 `tx`가 아니라 채굴 이벤트 `shake`를 대상으로 계산한다.

## 3. 더 구현해야 할 것

채굴을 실제 시스템으로 만들려면 아래가 추가로 필요하다.

1. `랜덤 챌린지 생성기`
- 누구도 미리 알 수 없는 epoch seed
- 특정 장소/시간/난이도/링크 타입을 제안

2. `Proof-of-Shake`
- 실제 물리적 handshake가 있었다는 증명
- 송신/수신/목격자의 서명과 radio 증거

3. `채굴 난이도 조절`
- 도시 과밀 지역은 보상 감소
- 저밀도/부족 지역은 보상 증가
- 반복 clique는 보상 급감

4. `게임 루프`
- 보물찾기, 숨바꼭질, 랜덤 quest
- 단, 위험한 이동이나 사생활 침해를 유도하면 안 됨

5. `발행량 제어`
- 초기에는 성장 보상
- 이후에는 자연 손실과 burn만 보충하는 유지 보상

## 4. 랜덤 챌린지 구조

네트워크는 epoch마다 예측 불가능한 seed를 만든다.

```text
R_e = Hash(
  previous_settlement_root,
  VRF_committee_output,
  delayed_reveal_entropy,
  epoch_number
)
```

여기서:

- `previous_settlement_root`: 이전 정산 상태
- `VRF_committee_output`: 검증자들이 만든 공개 검증 가능한 난수
- `delayed_reveal_entropy`: 미리 알 수 없게 지연 공개되는 난수
- `epoch_number`: 시간 구간 번호

챌린지:

```text
Challenge_c = H(R_e, cell_id, time_slot, challenge_type, difficulty_nonce)
```

챌린지는 다음을 지정한다.

| 필드 | 의미 |
| --- | --- |
| `cell_id` | H3/geohash 같은 지도 cell |
| `time_slot` | 유효 시간 |
| `challenge_type` | 어떤 Shake를 원하는지 |
| `difficulty` | 필요한 신규성/목격자/희소성 |
| `reward_budget` | 해당 챌린지에 배정된 보상 |

중요:

- 챌린지는 미리 역산할 수 없어야 한다.
- seed가 나오기 전에는 어느 cell/시간이 보상이 큰지 알 수 없어야 한다.
- seed가 나온 뒤에도 특정 사람을 지정하지 않고, `조건`만 지정해야 한다.

## 5. 채굴 Challenge 타입

### 5.1 Discovery Shake

서로 이전 접촉이 거의 없는 두 독립 cluster가 만난다.

보상 조건:

```text
N'_sr >= N_min
and m_eff >= m_min
and I_devloc >= I_min
```

목적:

- 새로운 사회적 링크 생성
- 네트워크 graph 확장

### 5.2 Bridge Shake

서로 다른 지역/커뮤니티 cluster를 연결한다.

보상 조건:

```text
CommunityDistance(s, r) >= d_min
and N'_sr >= N_min
```

목적:

- 같은 clique 안에서만 채굴하는 것을 막음
- 네트워크 전체 연결성 증가

### 5.3 Hidden Cell Shake

epoch seed가 특정 cell을 보물찾기 장소처럼 선택한다.

목적:

- Pokémon GO처럼 사람을 움직이게 함
- 과소 검증 지역에 사람을 유도

안전 조건:

- 사유지, 위험 지역, 도로 한가운데, 야간 위험 지역 제외
- 과도한 crowding 발생 시 reward 자동 감소

### 5.4 Witness Rescue

저밀도 지역이나 witness 부족 지역에서 목격자 역할을 수행한다.

목적:

- 농어촌/교외에서 결제 가능성 개선
- 네트워크 공공재 보상

### 5.5 Streak / Season Quest

금전 보상은 작고, 게임적 성취 보상 중심이다.

목적:

- 지속적 참여
- 과도한 금전 채굴 경쟁 완화

## 6. Proof-of-Shake 구조

채굴 증명은 아래를 포함한다.

```text
proof_shake = {
  challenge_id,
  epoch,
  cell_commitment,
  time_commitment,
  sender_ephemeral_id,
  receiver_ephemeral_id,
  witness_attestations[],
  radio_transcript_digest,
  gnss_time_digest,
  device_attestation_digest,
  novelty_commitment,
  signatures[]
}
```

검증 조건:

```text
ValidShake(proof) =
  ChallengeValid(challenge_id)
  and TimeValid(proof)
  and CellValid(proof)
  and CryptoValid(proof.signatures)
  and RadioConsistent(proof.radio_transcript_digest)
  and I_devloc >= I_min
  and m_eff >= m_min(challenge_type)
  and NoveltyScore >= N_required
```

개인정보 보호:

- 원시 위치와 원시 기기 ID를 그대로 공개하지 않는다.
- cell/time은 commitment 또는 coarse proof로 제출한다.
- 분쟁 시에만 세부 증거를 제한 공개한다.

## 7. 채굴 점수

채굴 점수는 다음처럼 둔다.

```text
MiningScore =
  ChallengeDifficulty
  * NoveltyScore
  * WitnessScore
  * ScarcityScore
  * IntegrityScore
  * AntiFarmScore
```

각 항:

```text
NoveltyScore = N'_sr
```

```text
WitnessScore = min(1, m_eff / m_target)
```

```text
ScarcityScore = sqrt(TargetDensity / max(ObservedMiningDensity, ε))
```

```text
IntegrityScore = I_devloc
```

```text
AntiFarmScore = exp(-μ C_cluster(t))
```

최종:

```text
MiningScore ∈ [0, 1]
```

보상:

```text
Reward_shake = RewardBudget_challenge * MiningScore
```

## 8. 보상 분배

채굴 보상은 당사자와 주변 목격자에게 나눈다.

초기 권장 분배:

| 참여자 | 비율 | 설명 |
| --- | ---: | --- |
| Shake 당사자 A | 22.5% | 실제 link 생성 |
| Shake 당사자 B | 22.5% | 실제 link 생성 |
| 목격자 pool | 45.0% | 독립 witness 기여도 비례 |
| 지역/anchor pool | 5.0% | 저밀도 인프라 보조 |
| protocol reserve | 5.0% | 분쟁/보안/운영 |

목격자 내부 분배:

```text
Reward_w =
  Reward_witness_pool * q_w / Σ_(u∈W) q_u
```

보증자는 채굴 보상 대상이 아니다.  
보증자는 신용 리스크 수수료를 받을 수 있지만, 신규 Shake 채굴 보상과 섞으면 안 된다.

## 9. 채굴 난이도와 보상 한도

채굴은 무한히 쉬워지면 안 된다. 네트워크는 epoch마다 목표 발행량을 정하고, 유효 Shake가 많으면 개별 보상을 낮춘다.

epoch 채굴 예산:

```text
Emission_epoch = E_epoch
```

유효 Shake 총점:

```text
TotalScore_epoch = Σ MiningScore_i
```

개별 보상:

```text
Reward_i = E_epoch * MiningScore_i / TotalScore_epoch
```

단, 1건 최대 보상:

```text
Reward_i <= R_max_per_shake
```

계정별 일일 최대 보상:

```text
Reward_account_day <= R_max_account_day
```

cluster별 일일 최대 보상:

```text
Reward_cluster_day <= R_max_cluster_day
```

지역별 최대 보상:

```text
Reward_cell_epoch <= R_max_cell_epoch
```

이 제한이 없으면 사람이 많은 지역과 자동화 clique가 채굴을 독식한다.

## 10. 발행량 모델

채굴 게임을 지속하려면 hard cap만으로는 어렵다. 보상이 언젠가 0이 되면 사람을 움직이게 하는 동력이 약해진다.

권장 모델은 `목표 공급량 + 유지 발행`이다.

### 10.1 초기 성장기

목표 공급량을 `S_target`이라 둔다.

초기 발행:

```text
Mint_t = E_0 * exp(-k t)
```

누적 공급량:

```text
S_t = Σ Mint_t - Burn_t - Lost_t
```

목표:

```text
S_t -> S_target
```

권장:

- `7~10년` 동안 대부분 발행
- 초기에는 네트워크 확장을 위해 보상 큼
- 시간이 갈수록 신규 발행 감소

### 10.2 유지기

유지기에는 새로 찍는 양이 자연 손실과 burn을 보충한다.

```text
Mint_maintenance =
  LostEstimate_t
  + Burn_t
  + SecurityBudget_t
  - FeeRevenue_t
```

상한:

```text
Mint_maintenance <= TailRate_max * S_circulating
```

권장 `TailRate_max`:

```text
0.5% ~ 1.5% per year
```

이렇게 하면 명목 공급량은 조금 늘 수 있지만, 실제 유통 가능 공급량은 안정된다.

## 11. 자연 손실과 burn

지속적인 채굴을 원하면 자연 손실 또는 burn이 필요하다.

가능한 sink:

1. 잃어버린 키와 장기 미사용 계정
2. 거래 수수료 일부 burn
3. 부정 채굴 slashing
4. 만료된 미수령 보상 회수
5. 보증자/목격자 위반 패널티
6. 선택적 premium quest 참가비

권장:

- 일반 잔액에 강제 demurrage를 걸면 반발이 크다.
- 대신 `미수령 보상`, `부정 보상`, `수수료 일부`, `장기 비활성 보상 계정`을 sink로 삼는 것이 낫다.

따라서 일반 사용자 잔액은 보존하고, 채굴/보상 계정 중심으로 자연 손실을 만든다.

## 11.1 거래 수수료 기반 sink와 채굴 지속성

지속 가능한 채굴은 신규 발행만으로 유지하면 안 된다. 거래가 많아질수록 수수료가 생기고, 그 수수료 일부가 채굴 보상 풀로 들어가야 한다.

기본 수수료:

```text
Fee_tx = max(F_min, f_rate * amount + f_fixed)
```

초기 권장값:

- `f_rate = 0.30%`
- `f_fixed = 0.01 V`
- 소액 보호를 위해 `F_min`은 너무 높게 두지 않음

수수료 분배:

```text
Fee_tx =
  MiningPool_tx
  + Burn_tx
  + Reserve_tx
  + SettlementSecurity_tx
```

초기 권장 비율:

| 항목 | 비율 | 목적 |
| --- | ---: | --- |
| `MiningPool` | 50% | Proof-of-Shake 보상 |
| `Burn` | 30% | 공급 sink |
| `Reserve` | 10% | 분쟁/보험/운영 |
| `SettlementSecurity` | 10% | 정산층 보안 예산 |

이 구조의 의미:

- 사용자가 거래할수록 시스템 전체에서 작은 손실이 발생한다.
- 그 손실 일부가 채굴자/목격자에게 재분배된다.
- 일부는 영구 burn되어 공급 압력을 낮춘다.
- 따라서 채굴은 거래 활동이 존재하는 한 지속 가능하다.

## 11.2 사용자 증가에 따른 거래량과 채굴 풀

가정:

- 사용자 1명당 하루 거래 `1건`
- 평균 거래 금액 `10 V`
- 수수료 `0.3% + 0.01 V`
- 수수료 중 `50%`를 채굴 풀로 배정
- 수수료 중 `30%`를 burn

계산:

| 활성 사용자 | 연 거래 수 | 연 거래액 | 연 수수료 풀 | 연 채굴 풀 | 연 burn |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | 3,650,000 | 36,500,000 V | 146,000 V | 73,000 V | 43,800 V |
| 100,000 | 36,500,000 | 365,000,000 V | 1,460,000 V | 730,000 V | 438,000 V |
| 1,000,000 | 365,000,000 | 3,650,000,000 V | 14,600,000 V | 7,300,000 V | 4,380,000 V |
| 10,000,000 | 3,650,000,000 | 36,500,000,000 V | 146,000,000 V | 73,000,000 V | 43,800,000 V |

평균 채굴 보상을 `0.5 V`로 두면:

| 활성 사용자 | 연 채굴 풀 | 지원 가능한 Shake 수/년 | 사용자당 월 평균 Shake 보상 기회 |
| ---: | ---: | ---: | ---: |
| 10,000 | 73,000 V | 146,000 | 1.22회 |
| 100,000 | 730,000 V | 1,460,000 | 1.22회 |
| 1,000,000 | 7,300,000 V | 14,600,000 | 1.22회 |
| 10,000,000 | 73,000,000 V | 146,000,000 | 1.22회 |

해석:

- 사용자 수가 늘면 거래량, 수수료, 채굴 풀도 같이 선형 증가한다.
- 사용자당 거래 빈도와 평균 거래액이 유지되면, 사용자당 채굴 기회도 안정적으로 유지된다.
- 즉, 채굴 보상을 무제한 신규 발행에 의존하지 않아도 된다.

일반식:

```text
AnnualMiningPool =
  U * tx_per_user_day * 365
  * (avg_amount * f_rate + f_fixed)
  * mining_share
```

사용자당 월 채굴 기회:

```text
ShakeChancePerUserMonth =
  AnnualMiningPool / AvgRewardPerShake / U / 12
```

## 11.3 순공급 변화

공급량 변화:

```text
ΔS =
  Mint_new
  + RewardRedistribution
  - Burn
  - Lost
```

단, 수수료를 모아 채굴자에게 주는 것은 원칙적으로 `재분배`다. 새로 찍는 `Mint_new`와 구분해야 한다.

유지기 목표:

```text
Mint_new <= Burn + Lost
```

더 보수적인 목표:

```text
Mint_new + ProtocolSubsidy <= Burn + Lost
```

즉, 장기적으로는 신규 발행보다 burn/lost가 같거나 커야 한다.

권장:

- 초기 성장기에는 `Mint_new > Burn + Lost` 허용
- 성장 감쇠기에는 `Mint_new ≈ Burn + Lost`
- 유지기에는 `Mint_new <= Burn + Lost`

이 구조라면 채굴은 계속되지만 순공급은 폭증하지 않는다.

## 12. 게임 루프

ShakeCheck 채굴은 보물찾기와 숨바꼭질의 중간이어야 한다.

기본 루프:

```text
랜덤 챌린지 공개
-> 참여자가 이동
-> 새로운 독립 cluster와 Shake
-> 주변 목격자가 증명
-> 점수 계산
-> epoch 종료 후 보상 분배
```

게임 요소:

| 요소 | 기능 |
| --- | --- |
| Treasure Cell | 특정 시간대 보상 cell |
| Hidden Link | 아직 연결되지 않은 community 간 link |
| Witness Call | witness 부족 지역 보상 |
| Season Badge | 비금전 성취 |
| Team Quest | 집단 이동 유도 |
| Low-density Bonus | 농어촌/교외 보상 강화 |

위험 방지:

- 운전 중 채굴 금지
- 사유지/위험지역 제외
- 야간 위험 cell 보상 제한
- 과밀 crowding 시 보상 자동 감소
- 같은 clique 반복 시 보상 0에 수렴

## 12.1 보물찾기형 지수 감소 보상

사용자의 호기심을 유지하려면 모든 사람이 같은 보상을 받으면 안 된다.  
하지만 1등만 보상하면 bot, 위험 이동, 과도한 경쟁이 생긴다.

권장 구조는 `대기 시간 안에서 지수 감소 보상`이다.

챌린지 공개 후 `T_window` 동안 보상을 지급한다.

```text
Reward_k = R_0 * exp(-λ_rank * (k - 1)) * exp(-λ_time * Δt_k)
```

여기서:

- `k`: 해당 챌린지를 유효하게 완료한 순위
- `Δt_k`: 챌린지 공개 후 완료까지 걸린 시간
- `R_0`: 1등 기준 보상
- `λ_rank`: 순위 감쇠
- `λ_time`: 시간 감쇠

초기값:

- `T_window = 30~90분`
- `λ_rank = 0.35`
- `λ_time = ln(2) / 30분`

순위 감쇠 예시, `R_0 = 1 V`, 순위 감쇠율 0.7:

| 순위 | 보상 | 전체 상위 10명 풀 내 비중 |
| ---: | ---: | ---: |
| 1 | 1.0000 V | 30.9% |
| 2 | 0.7000 V | 21.6% |
| 3 | 0.4900 V | 15.1% |
| 4 | 0.3430 V | 10.6% |
| 5 | 0.2401 V | 7.4% |
| 6 | 0.1681 V | 5.2% |
| 7 | 0.1176 V | 3.6% |
| 8 | 0.0824 V | 2.5% |
| 9 | 0.0576 V | 1.8% |
| 10 | 0.0404 V | 1.2% |

이 방식의 장점:

- 1등 보상이 가장 커서 탐험 동기가 생긴다.
- 늦게 온 사람도 일부 보상을 받아 좌절감이 낮다.
- bot이 1등을 독식해도 전체 풀이 모두 사라지지 않는다.
- 운영자는 `T_window`, `λ_rank`, `λ_time`으로 경쟁 강도를 조절할 수 있다.

## 12.2 거시적 GPS 힌트

보물찾기형 채굴은 힌트를 줄수록 재미있지만, 개인 privacy를 침해하면 안 된다.

허용 가능한 힌트:

- 큰 지도 cell 단위 힌트
- 예: `1~5km` geohash/H3 cell
- 특정 사람 위치가 아니라 `챌린지 가능 지역`만 표시
- 시간이 지날수록 cell을 점진적으로 좁힘

힌트 단계:

| 시간 | 힌트 정밀도 | 예시 |
| ---: | --- | --- |
| 공개 직후 | 매우 거시적 | 도시/구 단위 |
| 15분 후 | 중간 | 2~5km cell |
| 30분 후 | 좁음 | 500m~1km cell |
| 종료 직전 | 마지막 힌트 | 근처 landmark category |

금지:

- 특정 개인의 실시간 위치 표시
- 특정 사용자를 따라가게 만드는 힌트
- 집/학교/병원 등 민감 장소 노출
- 소수 사용자가 있는 cell에서 개인이 추론될 정도의 정밀도

Privacy 조건:

```text
HintAllowed(cell, time) iff
  k_anonymity(cell, time) >= k_min
  and CellIsSafe(cell)
  and NotSensitivePlace(cell)
```

초기값:

- `k_min = 20`
- 저밀도 지역에서는 더 큰 cell만 표시
- `k < 20`이면 힌트를 넓히거나 보상만 유지하고 위치 힌트는 비공개

## 12.3 안전한 숨바꼭질

숨바꼭질 느낌은 `사람`이 아니라 `장소/조건`을 숨겨야 한다.

잘못된 방식:

- 특정 사용자를 찾아가게 함
- 특정 목격자를 추적하게 함
- 실시간 위치를 노출함

올바른 방식:

- 특정 cell 안에서 새로운 독립 cluster와 Shake
- 특정 community bridge 조건 달성
- 특정 시간대에 witness 부족 지역 채우기
- 특정 landmark category 근처에서 Proof-of-Shake

즉:

```text
Hide location condition, not person.
```

개인을 숨기고 찾는 게임이 아니라, 네트워크가 원하는 `조건`을 찾는 게임이어야 한다.

## 13. 역산 불가능성

사용자가 원하는 조건은 `랜덤하게 난수로 제안되며 역으로 계산 불가능한 새로운 링크`다.

이를 위해:

1. epoch seed는 사전에 알 수 없어야 한다.
2. 챌린지 조건은 seed 이후에만 계산 가능해야 한다.
3. 개인별 target은 서버가 임의로 조작하지 못하도록 VRF proof를 붙인다.
4. 채굴자는 target을 보고 사람을 찾아갈 수 있지만, 미리 대량 준비할 수 없어야 한다.

개인별 챌린지:

```text
PersonalChallenge_u =
  VRF(user_secret, R_e || coarse_region || epoch)
```

검증:

```text
VerifyVRF(user_pub, PersonalChallenge_u)
```

이 방식이면 네트워크가 특정 사람을 임의로 차별하기 어렵고, 사용자는 자기 챌린지가 조작되지 않았음을 검증할 수 있다.

## 14. 채굴과 결제의 분리

중요한 설계 원칙:

> 결제하기 위해 채굴할 필요는 없고, 채굴하기 위해 결제 금액을 만들 필요도 없다.

이유:

- 채굴을 결제 금액에 묶으면 가짜 결제가 늘어난다.
- 채굴은 별도 `Shake proof`로 처리해야 한다.
- 결제 check는 안전성 중심이고, 채굴 Shake는 신규성/게임성 중심이다.

따라서:

```text
PaymentReward != MiningReward
```

결제 검증 보상은 수수료 기반.  
채굴 보상은 epoch 발행 예산 기반.

## 15. 초기 채굴 한도 제안

시스템 초기에는 보상을 낮게 시작해야 한다. 너무 크면 공모와 자동화가 먼저 온다.

권장 v0:

| 항목 | 시작값 |
| --- | ---: |
| 1 Shake 최대 보상 | `0.1~1.0 V` |
| 계정 일일 최대 채굴 | `3~10 V` |
| cluster 일일 최대 채굴 | `5~20 V` |
| cell epoch 최대 보상 | 전체 epoch 예산의 `0.5~2%` |
| witness 1인 최대 일일 보상 | `1~5 V` |
| 반복 clique 보상 | 지수 감쇠로 0에 수렴 |

성장 후:

- 정상 사용자 참여율이 높아지면 보상보다 utility가 중요해져야 한다.
- 채굴 보상은 생활비 수준이 아니라 참여 유도/게임 보상 수준으로 유지해야 한다.
- 전문 채굴자가 독식하는 순간 Bitcoin식 문제가 반복된다.

## 16. 어느 정도까지 증가시킨 후 유지할까

공급량은 아래 3단계가 적당하다.

### Phase 1: Bootstrapping

- 기간: 0~2년
- 목적: 사용자 이동과 witness 인프라 확보
- 발행률: 높음
- 리스크: 사냥꾼/공모 채굴 유입

### Phase 2: Growth Decay

- 기간: 2~7년
- 목적: 발행 감소, utility 증가
- 발행률: 매년 감소
- 보상은 저밀도/신규 링크 중심으로 이동

### Phase 3: Maintenance

- 기간: 7년 이후
- 목적: 유통 공급 안정과 지속적 게임 루프 유지
- 발행률: 자연 손실 + burn + 보안 예산 보충
- 상한: 연 `0.5~1.5%`

최종 방향:

```text
NetSupplyGrowth ≈ 0
```

즉, 명목 채굴은 계속되지만 실제 유통 공급은 안정된다.

## 17. 무결성 조건

채굴 보상은 아래 조건에서만 지급한다.

```text
MintReward(shake) iff
  ValidChallenge(challenge_id)
  and ValidShake(proof)
  and MiningScore >= Score_min
  and NotDuplicate(shake)
  and NotCliqueFarm(shake)
  and RewardCapsNotExceeded(account, cluster, cell)
```

공격 기대값:

```text
EV_farm =
  ExpectedMiningReward
  - MovementCost
  - CoordinationCost
  - DeviceCost
  - P_detect * Penalty
```

방어 조건:

```text
EV_farm_repeated_clique < EV_honest_new_shake
```

이 조건이 성립해야 채굴이 사람을 움직이는 게임이 되고, 같은 사람들끼리 반복하는 농장이 되지 않는다.

## 18. 최종 결론

ShakeCheck 채굴은 다음처럼 정의해야 한다.

> 네트워크가 예측 불가능한 랜덤 챌린지로 특정 시간/장소/링크 타입을 제안하고, 참여자가 실제 세계에서 새로운 독립 cluster 간 Shake를 만들며, 주변 목격자가 이를 증명하면 제한된 epoch 예산 안에서 보상을 받는 게임형 Proof-of-Shake

이 방식이면 사용자를 Pokémon GO처럼 움직이게 할 수 있다.  
하지만 보상은 반드시 낮은 단위부터 시작하고, 반복 clique와 자동화는 보상이 0으로 수렴해야 한다.

가장 중요한 결론:

1. 채굴은 결제와 분리한다.
2. 난수 챌린지는 VRF/epoch seed로 예측 불가능하게 만든다.
3. 보상은 신규성, 독립성, 희소 지역성, 목격 품질에 비례한다.
4. 발행은 초기 성장 후 자연 손실과 burn만 보충하는 유지 발행으로 바꾼다.
5. 일반 잔액을 강제 감소시키지 말고, 수수료 burn/미수령 보상/부정 보상 몰수로 sink를 만든다.
6. 채굴 보상은 생계형 채굴이 아니라 게임형 참여 보상 수준이어야 한다.
7. 움직이지 않는 PC의 수익은 Proof-of-Shake 채굴이 아니라 별도 Stationary Service Reward로 분리해야 한다.

## 19. 다음 구현 항목

실제 구현을 위해 필요한 순서는 다음이다.

1. `Challenge` 데이터 구조
2. epoch seed / VRF 생성과 검증
3. `ProofOfShake` 메시지 구조
4. `MiningScore` 계산기
5. reward cap 엔진
6. 반복 clique 탐지기
7. cell safety filter
8. season/quest 시스템
9. 발행량 조절기
10. 채굴 보상과 결제 수수료 보상의 분리 회계
