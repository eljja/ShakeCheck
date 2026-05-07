# ShakeCheck 보증자/목격자 기반 한도 확장 메커니즘

작성일: 2026-05-06  
관련 문서:
- `shakecheck-online-bilateral-pending-ko.md`
- `shakecheck-integrity-conditions-ko.md`
- `shakecheck-personal-pc-vault-ko.md`

## 1. 목적

기존 `온라인 1:1 조건부 수취`는 안전하지만 한도가 낮다. 외부 witness가 없으면 수신자의 `available balance`를 바로 늘릴 수 없기 때문이다.

이 문서는 1:1 거래를 `보증자(guarantor)`와 `목격자(witness)`가 참여하는 구조로 확장해, 보증자가 충분한 재력과 신뢰성을 가질 때 허용 한도를 논리적으로 늘리는 방법을 정의한다.

핵심 질문은 다음이다.

> 보증자와 수신자가 공모해 사기를 칠 수 있는가?

답은 `그냥 보증한다`면 가능하다.  
하지만 보증자가 자기 자산을 잠그고, 공모 시 잃는 금액이 얻는 금액보다 커지게 만들면 해결 가능하다.

## 2. 역할 정의

거래 참여자는 네 종류다.

| 역할 | 기호 | 설명 |
| --- | --- | --- |
| 송신자 | `S` | 금액을 보내는 사람 |
| 수신자 | `R` | 금액을 받는 사람 |
| 보증자 | `G` | 거래가 실패하면 일부 또는 전부를 대신 책임지는 사람 |
| 목격자 | `W` | 근접성/상황/서명 사실을 관측해 증언하는 사람 |

보증자와 목격자는 다르다.

- `목격자`: 봤다는 사실을 증명한다. 책임 금액은 작거나 없다.
- `보증자`: 자기 신용/보증금을 걸고 거래 한도를 키운다.

따라서 보증자는 단순 witness보다 훨씬 강한 책임을 진다.

## 3. 핵심 결론

보증자 기반 한도 확장은 가능하다. 단, 아래 조건이 모두 필요하다.

```text
GuarantorValid(G)
and GuarantorBondLocked(G, tx)
and GuarantorIndependent(G, R)
and GuarantorExposureSafe(G)
and CollusionEV(G, R) < 0
```

쉽게 말하면:

1. 보증자가 실제 자산/평판/검증 이력이 있어야 한다.
2. 거래마다 보증금 또는 신용한도가 실제로 잠겨야 한다.
3. 보증자와 수신자가 같은 사람/가족/회사/공모 clique이면 안 된다.
4. 보증자의 전체 노출액이 감당 가능한 범위여야 한다.
5. 보증자와 수신자가 공모해도 기대이익이 음수여야 한다.

## 4. 보증자 신뢰 점수

보증자 `G`의 신뢰 점수를 다음처럼 둔다.

```text
Trust_G = f(Capital_G, History_G, Slashing_G, Diversity_G, I_devloc_G)
```

단순 시작식:

```text
Trust_G =
  min(1, Capital_G / Capital_ref)
  * History_G
  * Slashing_G
  * Diversity_G
  * I_devloc_G
```

각 항:

- `Capital_G`: 잠글 수 있는 보증 자산
- `Capital_ref`: 기준 보증 자산
- `History_G`: 과거 정상 보증 이력, 0~1
- `Slashing_G`: 과거 몰수/분쟁 이력 반영, 0~1
- `Diversity_G`: 특정 수신자/집단에 치우치지 않았는지, 0~1
- `I_devloc_G`: 보증자 기기/위치 무결성, 0~1

보증자는 부자이기만 하면 안 된다.  
특정 수신자만 반복 보증하거나, 같은 clique 안에서만 보증하면 `Diversity_G`가 낮아져 한도가 줄어든다.

## 5. 보증 가능 한도

보증자가 늘릴 수 있는 한도는 다음 중 가장 작은 값으로 제한한다.

```text
GuaranteeLimit_G(tx) = min(
  α * LockedBond_G,
  β * Capital_G * Trust_G,
  γ * RemainingExposure_G,
  δ * Independence(G, R) * Capital_G
)
```

각 항:

- `LockedBond_G`: 이번 거래에 실제로 잠근 보증금
- `Capital_G`: 검증된 보증 자산
- `RemainingExposure_G`: 전체 보증 노출 한도 중 남은 부분
- `Independence(G, R)`: 보증자와 수신자의 독립성

초기 보수값:

- `α = 5`
- `β = 0.05`
- `γ = 1`
- `δ = 0.02`

해석:

- 보증자가 `10 V`를 잠그면 최대 `50 V` 정도까지만 보증
- 아무리 재력이 커도 한 수신자에게 자본의 `2%` 이상 보증하지 않음
- 보증자와 수신자 독립성이 낮으면 보증한도가 자동 축소

## 6. 보증자-수신자 공모 모델

가장 위험한 공격:

1. 수신자 `R`이 가짜 거래를 만든다.
2. 보증자 `G`가 이 거래를 보증한다.
3. `R`은 보류 금액을 빠르게 사용하려 한다.
4. 거래가 실패하면 손실을 네트워크나 다른 참여자에게 떠넘긴다.

이를 막으려면 공모 기대값이 음수여야 한다.

```text
EV_collusion = Gain_R + Gain_G - ExpectedSlash_G - ExpectedPenalty_R - FutureValueLoss_G
```

무결 조건:

```text
EV_collusion < 0
```

이를 더 구체화하면:

```text
Gain_R + Gain_G
<
P_detect * (Slash_G + Penalty_R)
+ ReputationLoss_G
+ FutureFeeLoss_G
```

즉, 보증자와 수신자가 나눠 먹을 수 있는 금액보다, 걸렸을 때 보증자가 잃는 보증금/평판/미래 수익이 더 커야 한다.

## 7. 보증자 공모 방어 장치

### 7.1 보증금 실제 잠금

보증자는 서명만 하면 안 된다. 거래마다 일부 자산이 잠겨야 한다.

```text
locked_bond_G(tx) >= RequiredGuarantorBond(tx)
```

기본식:

```text
RequiredGuarantorBond(tx) =
  σ * amount * Risk(tx) / P_detect(G)
```

초기값:

- `σ = 0.2` for Level 2
- `σ = 0.5` for Level 3
- `σ = 1.0` for Level 4-like pending

즉, 외부 witness가 약할수록 보증자 보증금 비율이 커진다.

### 7.2 수신자 사용 가능 한도 제한

보증자가 있어도 수신자가 즉시 전체 금액을 쓰게 하면 위험하다.

수신자의 즉시 사용 가능 금액:

```text
AvailableNow_R =
  min(amount, GuaranteeLimit_G, ReceiverLimit_R) * ReleaseRatio
```

`ReleaseRatio`:

| 위험 상태 | `ReleaseRatio` |
| --- | ---: |
| 보증자 2명 이상, 독립성 높음 | 80% |
| 보증자 1명, 독립성 높음 | 50% |
| 보증자 1명, 수신자와 약한 관계 | 20% |
| 독립성 낮음 | 0% |

나머지는 pending으로 둔다.

### 7.3 보증자-수신자 독립성

보증자와 수신자의 관계 점수:

```text
Independence(G, R) = 1 - P_same_or_colluding(G, R)
```

조건:

```text
Independence(G, R) >= 0.7
```

미달 시:

- 보증한도 축소
- 즉시 사용 가능 금액 0
- 추가 보증자 요구

### 7.4 보증자 집중도 제한

보증자가 특정 수신자에게 반복 보증하면 위험하다.

```text
Concentration(G, R) = Exposure(G, R) / TotalExposure(G)
```

조건:

```text
Concentration(G, R) <= c_max
```

초기값:

- 일반 보증자: `c_max = 10%`
- 검증된 기관형 보증자: `c_max = 5%`

역설적으로 기관형 보증자는 더 엄격해야 한다. 한 곳에 몰리는 순간 시스템 리스크가 커진다.

### 7.5 다중 보증자 분산

고액 거래는 보증자 1명만으로 처리하지 않는다.

```text
GuaranteeScore(tx) = Σ_(g∈G) GuaranteeLimit_g * Independence(g, R) * Diversity_g
```

승인 조건:

```text
GuaranteeScore(tx) >= amount * RequiredCoverageRatio
```

초기값:

| 거래 위험 | `RequiredCoverageRatio` |
| --- | ---: |
| 낮음 | 1.0 |
| 중간 | 1.5 |
| 높음 | 2.0 |

즉, 고위험 거래는 금액보다 큰 총 보증 커버리지를 요구한다.

## 8. 목격자와 보증자의 조합

목격자는 금전 책임이 약하고, 보증자는 금전 책임이 강하다. 둘을 함께 쓰면 한도를 효율적으로 늘릴 수 있다.

최종 승인 점수:

```text
S_total =
  S_witness
  + λ_g * log(1 + GuaranteeScore)
  + λ_a * AnchorScore
```

한도:

```text
L_max =
  L_base(Level)
  * (1 + η_w * m_eff)
  * (1 + η_g * log(1 + GuaranteeScore))
  * I_devloc
```

하지만 상한을 둔다.

```text
L_max <= HardCap(Level, AccountTier)
```

초기값:

- `η_w = 0.3`
- `η_g = 0.5`
- `λ_g = 1.0`
- `λ_a = 1.0`

## 9. 예시 계산

### 9.1 보증자 1명, 정상 독립

상황:

- 거래 금액 `amount = 40 V`
- 보증자 locked bond `10 V`
- `α = 5`
- 보증자-수신자 독립성 `0.9`
- `Trust_G = 0.8`

보증 한도:

```text
GuaranteeLimit ≈ 10 * 5 * 0.9 * 0.8 = 36 V
```

결론:

- `40 V` 전액 즉시 사용은 불가
- `36 V`까지 보증 인정 가능
- 나머지 `4 V`는 pending

### 9.2 보증자와 수신자가 강하게 연결됨

상황:

- 거래 금액 `40 V`
- locked bond `10 V`
- 독립성 `0.2`
- `Trust_G = 0.8`

보증 한도:

```text
GuaranteeLimit ≈ 10 * 5 * 0.2 * 0.8 = 8 V
```

결론:

- 실질 보증 효과가 거의 없음
- 즉시 사용 가능 금액은 0~8 V
- 추가 독립 보증자 또는 witness 필요

### 9.3 보증자-수신자 공모

상황:

- 수신자가 얻으려는 금액 `40 V`
- 보증자 몫 `10 V`
- 탐지 확률 `P_detect = 0.6`
- 보증자 slash `Slash_G = 60 V`
- 수신자 penalty `Penalty_R = 20 V`
- 보증자 미래 수익 손실 `FutureFeeLoss_G = 30 V`

공모 기대값:

```text
EV_collusion =
  40 + 10 - 0.6*(60 + 20) - 30
  = 50 - 48 - 30
  = -28 V
```

결론:

- 공모 기대값이 음수
- 보증자와 수신자가 협력해도 평균적으로 손해
- 이 조건이면 보증자 기반 한도 확장을 무결성 논리에 포함할 수 있다.

## 10. 구현 가능한 알고리즘

거래 승인 로직:

```text
for each guarantor g:
    if not SignatureValid(g):
        reject g
    if not BondLocked(g, tx):
        reject g
    if Independence(g, receiver) < 0.7:
        discount g heavily
    if Concentration(g, receiver) > c_max:
        discount g heavily
    if Exposure(g) > ExposureLimit(g):
        reject g

GuaranteeScore = sum(discounted_guarantee_limits)

if GuaranteeScore >= amount * RequiredCoverageRatio:
    allow_capture_up_to(amount)
else:
    allow_capture_up_to(GuaranteeScore / RequiredCoverageRatio)
    keep_remaining_pending()
```

추가 조건:

```text
EV_collusion(g, receiver, tx) < 0
```

이 조건이 만족되지 않으면 보증자의 한도 확장 효과는 0으로 둔다.

## 11. 보증자가 충분히 강하면 한도를 얼마나 늘릴 수 있나

초기 운영 기준:

| 기본 상태 | 보증자 없음 | 보증자 1명 | 보증자 2명 이상 |
| --- | ---: | ---: | ---: |
| Level 2 | 25~50 V | 50~150 V | 150~500 V |
| Level 3 | 5~12.5 V | 25~75 V | 75~250 V |
| Level 4 pending | 1~25 V pending | 10~50 V partially available | 50~150 V partially available |

단, 이 표는 아래 조건에서만 유효하다.

- 보증금이 실제로 잠겨 있음
- 보증자와 수신자의 독립성 `>= 0.7`
- 보증자 집중도 제한 충족
- 공모 기대값 음수
- 수신자 즉시 사용 가능 금액은 보증 커버리지 이내

## 12. 가장 중요한 설계 결론

보증자 기반 확장은 가능하다.  
하지만 보증자를 `믿을 만한 사람`으로 정의하면 실패한다.

보증자는 반드시 다음처럼 정의해야 한다.

> 보증자는 거래 실패 시 자기 잠긴 자산이 먼저 몰수되는 underwriter다.

단, 개인 PC Vault 자산은 보증자 자산으로 자동 편입되지 않는다. 보증자가 되려면 별도 `Guarantor Vault`를 만들고 명시적으로 opt-in해야 한다.

이 정의를 쓰면 보증자-수신자 공모 문제는 다음 조건으로 제어된다.

```text
Gain_R + Gain_G
<
P_detect * (Slash_G + Penalty_R)
+ ReputationLoss_G
+ FutureFeeLoss_G
```

이 부등식이 성립하면 공모는 평균적으로 손해다.

## 13. ShakeCheck 무결성 문장 업데이트

보증자 모델을 포함한 무결성 조건:

```text
Integrity(tx) =
  CryptoValid(tx)
  and BalanceHeld(tx)
  and NonceUnique(tx)
  and I_devloc >= I_min
  and (
    m_eff >= m_min
    or GuaranteeScore >= amount * RequiredCoverageRatio
    or AnchorValid(tx)
  )
  and EV_attack < 0
  and EV_collusion < 0
```

최종 주장:

> ShakeCheck는 주변 witness가 부족한 환경에서도, 보증자가 충분한 잠긴 자산과 독립성을 제공하고 보증자-수신자 공모 기대값이 음수일 때, 한도를 논리적으로 확장할 수 있다.

## 14. 남는 리스크

완전히 사라지지 않는 리스크:

1. 보증자 시장이 소수 대형 보증자로 집중될 수 있다.
2. 보증자와 수신자의 실제 관계를 완벽히 알 수 없다.
3. 기관형 보증자가 생기면 탈중앙성이 약해질 수 있다.
4. 보증금이 너무 크면 참여 장벽이 높아진다.
5. 보증금이 너무 작으면 공모 공격이 유리해진다.

따라서 보증자 모델은 `탈중앙 witness`를 대체하는 것이 아니라, `저밀도/저 witness 환경에서 한도를 보조적으로 확장하는 계층`으로만 써야 한다.

## 15. 다음 단계

다음에 계산해야 할 것은 아래다.

1. 보증자 신뢰 점수별 실제 `GuaranteeLimit` 표
2. 공모 기대값 `EV_collusion` 시뮬레이션
3. 보증자 집중도 제한이 전체 유동성에 주는 영향
4. 보증자 slashing 규칙
5. 보증자 시장이 중앙화되지 않도록 하는 상한 규칙
