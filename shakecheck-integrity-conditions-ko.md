# ShakeCheck Check 무결성 조건 메모

작성일: 2026-05-06  
관련 문서:
- `shakecheck-feasibility-memo-ko.md`
- `shakecheck-density-scenario-validation-ko.md`
- `shakecheck-global-operability-architecture-ko.md`
- `shakecheck-online-bilateral-pending-ko.md`
- `shakecheck-guarantor-witness-credit-ko.md`
- `shakecheck-mining-game-economics-ko.md`
- `shakecheck-stationary-node-economics-ko.md`
- `shakecheck-scaled-stationary-operator-ko.md`

## 1. 먼저 정의해야 할 것

`완전무결성`을 문자 그대로 해석하면, 현실 사회의 어떤 결제 시스템도 완전무결하지 않다. 현금은 위조될 수 있고, 수표는 부도날 수 있고, 신용카드는 도난/차지백/승인취소가 있다. 암호화폐도 키 탈취, 51% 공격, 소프트웨어 버그, 사회적 공모가 있다.

따라서 ShakeCheck에서 말할 수 있는 무결성은 아래 정의가 맞다.

> 정상 사회 조건에서 공격자의 기대이익이 음수가 되고, 위조 거래가 최종 정산까지 통과할 확률이 실질적으로 0에 가까우며, 정직한 거래는 지연되더라도 결국 확정되는 상태

즉, `절대적 완전성`이 아니라 `운영 가능한 강무결성`이다. 이 정의라면 일반 사회에서 존재한다고 말할 수 있다. 실제로 신용카드, 수표, 은행 송금도 이런 방식으로 운영된다.

## 2. ShakeCheck 무결성의 4층 구조

ShakeCheck의 check는 한 가지 증거로 무결성을 얻지 않는다. 네 층이 동시에 맞아야 한다.

```mermaid
flowchart TD
    A["1. 암호학적 무결성<br/>서명, nonce, 잔액 hold"] --> B["2. 물리적 무결성<br/>근접 handshake, GNSS, radio 증거"]
    B --> C["3. 사회적 독립성<br/>서로 다른 사람/cluster witness"]
    C --> D["4. 경제적 무결성<br/>공격 비용 > 기대 이익"]
    D --> E["최종 Check 무결성"]
```

각 층의 의미는 다음이다.

| 층 | 막는 것 | 핵심 조건 |
| --- | --- | --- |
| 암호학적 무결성 | 서명 위조, 중복 사용 | 양자내구성 서명, nonce 유일성, 잔액 hold |
| 물리적 무결성 | GPS spoofing, relay, fake proximity | BLE/Wi-Fi/UWB, GNSS, 기기 무결성, 이동 일관성 |
| 사회적 독립성 | 한 사람이 여러 기기 동원, 공모 clique | person cluster 감쇠, witness 다양성 |
| 경제적 무결성 | 반복 채굴, 사기 수익화 | 보상 감쇠, 한도, 패널티, 탐지 확률 |

## 3. Check가 무결하다는 조건

거래 `tx`가 최종적으로 무결하려면 다음 조건이 모두 참이어야 한다.

```text
Integrity(tx) =
  CryptoValid(tx)
  and BalanceHeld(tx)
  and NonceUnique(tx)
  and PhysicalConsistent(tx)
  and SociallyIndependent(tx)
  and EconomicallyUnprofitableToAttack(tx)
```

쉽게 말하면:

1. 서명이 맞아야 한다.
2. 송신자 잔액이 실제로 잠겨야 한다.
3. 같은 돈을 다른 곳에 또 쓰면 안 된다.
4. 위치/시간/기기 정보가 말이 되어야 한다.
5. 주변 인정자가 실제로 서로 독립적이어야 한다.
6. 속여서 얻는 이익보다 속이는 비용과 처벌이 커야 한다.

## 4. 수식 1: 암호학적 무결성

송신자와 수신자가 같은 거래 intent에 서명한다.

```text
sig_sender   = Sign(sender_key, tx_intent)
sig_receiver = Sign(receiver_key, tx_intent)
```

검증:

```text
CryptoValid(tx) =
  Verify(sender_pub, tx_intent, sig_sender)
  and Verify(receiver_pub, tx_intent, sig_receiver)
```

중복 사용 방지:

```text
NonceUnique(tx) = nonce_sender not in UsedNonces(sender)
```

잔액 hold:

```text
BalanceHeld(tx) = available_sender >= amount
```

hold 후:

```text
available_sender -= amount
held_sender += amount
```

이 조건이 있으면 외부 witness가 없어도 최소한 `송신자가 같은 돈을 동시에 여러 번 쓰는 것`을 막는 기반이 생긴다.

## 5. 수식 2: 물리적 무결성

위치값 하나만 믿으면 안 된다. Pokémon GO 같은 위치 기반 시스템도 GPS spoofing을 GPS 하나로 막지 않는다. ShakeCheck도 위치/기기 무결성을 점수로 둔다.

```text
I_devloc = I_device * I_location * I_motion * I_radio
```

각 항:

- `I_device`: 정상 앱/정상 기기/attestation 점수
- `I_location`: GNSS, Wi-Fi, 셀룰러 위치 일관성
- `I_motion`: 불가능한 이동 속도 여부
- `I_radio`: BLE/Wi-Fi/UWB 근접 신호 일관성

범위:

```text
0 <= I_devloc <= 1
```

승인 점수에 반영:

```text
S'_tx = S_tx * I_devloc
```

또는 threshold에 반영:

```text
Θ'_tx = Θ_tx + κ(1 - I_devloc)
```

즉, 기기/위치가 의심스러우면 같은 witness 수가 있어도 거래가 더 어려워진다.

## 6. 수식 3: 사회적 독립성

ShakeCheck에서 가장 중요한 조건이다. 5대의 기기가 아니라 5명의 독립성이 필요하다.

기기 `i`, `j`가 같은 사람 또는 같은 공모군일 확률을:

```text
P_same(i,j)
```

라고 하자.

독립성 계수:

```text
I_ij = 1 - P_same(i,j)
```

신규성 보정:

```text
N'_ij(t) = N_ij(t) * I_ij^β
```

여기서 `β > 1`이면 같은 사람의 여러 기기를 강하게 깎는다.

witness 집합 `W`의 실효 witness 수:

```text
m_eff = Σ_(w∈W) D_w * U_w * I_w
```

각 항:

- `D_w`: 다른 witness들과의 다양성
- `U_w`: 물리 계층 신뢰
- `I_w`: person cluster 독립성

무결 조건:

```text
m_eff >= m_min(Level, amount, risk)
```

## 7. 수식 4: 경제적 무결성

일반 사회에서 결제 시스템이 유지되는 핵심은 이 식이다.

```text
ExpectedGain_attack < ExpectedCost_attack
```

이를 풀면:

```text
G * P_success < C_setup + C_operation + P_detect * Penalty
```

의미:

- `G`: 공격으로 얻을 수 있는 금액
- `P_success`: 공격이 최종 정산까지 통과할 확률
- `C_setup`: 여러 기기, 계정, 위치 조작 준비 비용
- `C_operation`: 반복 운영 비용
- `P_detect`: 탐지 확률
- `Penalty`: 잔액 몰수, 보상 제외, 계정 제한, 법적/사회적 비용

ShakeCheck는 이 부등식이 항상 공격자에게 불리하도록 설계해야 한다.

```text
G * P_success - C_setup - C_operation - P_detect * Penalty < 0
```

이 값이 음수이면 공격자는 평균적으로 손해를 본다.

## 8. 그래프 1: witness 수와 위조 성공 확률

공격자가 전체 참여 cluster 중 일부 `p_bad`를 장악한다고 하자.  
무작위 witness `m`명이 모두 공격자 편일 확률은 단순화하면:

```text
P_fake = p_bad^m
```

예시:

| 공격자 비율 `p_bad` | `m=1` | `m=2` | `m=3` | `m=5` |
| ---: | ---: | ---: | ---: | ---: |
| 10% | 10.0% | 1.0% | 0.1% | 0.001% |
| 20% | 20.0% | 4.0% | 0.8% | 0.032% |
| 30% | 30.0% | 9.0% | 2.7% | 0.243% |
| 50% | 50.0% | 25.0% | 12.5% | 3.125% |

시각화:

```text
P_fake
50% |■■■■■■■■■■ m=1, p_bad=50%
25% |■■■■■       m=2, p_bad=50%
12% |■■          m=3, p_bad=50%
 3% |■           m=5, p_bad=50%
 1% |■           m=2, p_bad=10%
0.1%|·           m=3, p_bad=10%
```

해석:

- witness 수가 늘수록 위조 성공 확률은 지수적으로 줄어든다.
- 하지만 witness가 서로 독립적일 때만 이 식이 맞다.
- 같은 사람이 여러 기기를 들고 있으면 `m`이 아니라 `m_eff`를 써야 한다.

따라서 실제 식은:

```text
P_fake ≈ p_bad^(m_eff)
```

이다.

## 9. 그래프 2: 독립성이 무너지면 witness 수가 사라진다

기기 수가 5대라도 같은 사람의 기기라면 실효 witness 수는 낮다.

```text
m_eff = Σ D_w * U_w * I_w
```

예시:

| 상황 | raw 기기 수 | 독립성 평균 | `m_eff` |
| --- | ---: | ---: | ---: |
| 서로 다른 5명 | 5 | 0.9 | 4.5 |
| 친구 3명 + 같은 사람 기기 2대 | 5 | 0.6 | 3.0 |
| 한 사람의 기기 5대 | 5 | 0.1 | 0.5 |
| 공모 clique 5대 | 5 | 0.3 | 1.5 |

시각화:

```text
서로 다른 5명          m_eff 4.5 |■■■■▌
친구 3명+중복기기       m_eff 3.0 |■■■
공모 clique            m_eff 1.5 |■▌
한 사람 기기 5대        m_eff 0.5 |▌
```

결론:

> ShakeCheck의 무결성은 기기 수가 아니라 독립 cluster 수에서 나온다.

## 10. 그래프 3: 공격 이익이 음수가 되는 지점

공격 기대값:

```text
EV_attack = G * P_success - C_attack - P_detect * Penalty
```

예시:

- 공격 목표 금액 `G = 100`
- 공격 준비/운영 비용 `C_attack = 20`
- 탐지 시 패널티 `Penalty = 200`

| `P_success` | `P_detect` | `EV_attack` | 판정 |
| ---: | ---: | ---: | --- |
| 50% | 10% | `100*0.5 - 20 - 200*0.1 = 10` | 공격 유리 |
| 20% | 20% | `20 - 20 - 40 = -40` | 공격 불리 |
| 5% | 30% | `5 - 20 - 60 = -75` | 공격 불리 |
| 1% | 50% | `1 - 20 - 100 = -119` | 공격 불리 |

시각화:

```text
EV_attack
 +10 |■■ 공격 유리
   0 |──────── 손익분기
 -40 |■■■■ 공격 불리
 -75 |■■■■■■■ 공격 불리
-119 |■■■■■■■■■■■ 공격 불리
```

무결성이 유지되는 사회적 조건:

```text
EV_attack < 0
```

이 조건이 넓은 지역과 대부분의 금액 구간에서 유지되면, 일반 사회에서 ShakeCheck는 운영상 무결하다고 말할 수 있다.

## 11. Level별 무결성 조건

### 11.1 Level 1: 주변 witness 3+

무결 조건:

```text
S'_tx >= Θ_tx
and m_eff >= 3
and NonceUnique(tx)
and BalanceHeld(tx)
```

사회적 의미:

- 주변 독립 witness가 충분하므로 즉시 승인 가능
- 일반 도시 core에서 가장 강한 형태

### 11.2 Level 2: witness 1~2 + merchant/hub

무결 조건:

```text
S'_tx + AnchorScore >= Θ_tx
and BalanceHeld(tx)
and AnchorValid(tx)
```

사회적 의미:

- 편의점, 터미널, 캠퍼스처럼 신뢰 가능한 local anchor가 있는 곳
- 완전한 군중 witness는 아니지만 현실 결제에서는 충분히 강함

### 11.3 Level 3: 온라인 보류 정산

무결 조건:

```text
BilateralSigned(tx)
and BalanceHeld(tx)
and ExternalRecognition(tx) before expiry_time
```

사회적 의미:

- 수표나 카드 authorization처럼 시작과 확정을 분리
- 즉시 완료가 아니라 보류 후 확정

### 11.4 Level 4: 온라인 1:1 조건부 수취

무결 조건:

```text
BilateralSigned(tx)
and BalanceHeld(tx)
and pending_receiver += amount
and available_receiver unchanged
```

중요:

- 이 단계에서는 최종 결제가 아니다.
- 수신자는 `받을 예정인 금액`만 가진다.
- 외부 인정 전에는 재송금/인출/고액 사용이 제한된다.

이 방식이면 외부 witness가 없어도 거래 intent는 안전하게 시작할 수 있다. 하지만 최종 무결성은 외부 인정이 붙은 뒤에만 생긴다.

## 12. 일반 사회에서 무결성이 존재하려면

다음 사회 조건이 필요하다.

1. 대부분의 사람은 공격자가 아니다.
2. 대부분의 기기는 정상 OS와 정상 앱을 쓴다.
3. 사람들은 매번 같은 clique로만 거래하지 않는다.
4. 공격자가 다수의 독립 사람을 매수하는 비용은 높다.
5. 부정 거래가 반복되면 계정 신뢰도와 한도가 떨어진다.
6. 법적/사회적/경제적 패널티가 존재한다.
7. 저위험 거래는 빠르게, 고위험 거래는 느리게 처리해도 사회적으로 허용된다.

이 조건들은 현대 사회에서 대체로 성립한다.  
그래서 신용카드와 수표도 `절대 위조 불가능`해서가 아니라, `대부분의 상황에서 공격이 손해`이기 때문에 작동한다.

ShakeCheck도 같은 원리다.

## 13. 누구나 이해할 수 있는 비유

ShakeCheck check는 한 사람이 “나 돈 보냈어”라고 말하는 것을 믿지 않는다.

대신 네 가지를 본다.

1. 그 사람이 진짜 서명했는가
2. 그 돈이 실제로 잠겼는가
3. 주변 독립 사람들이 그 상황을 봤는가
4. 속이려면 얻는 돈보다 더 큰 비용을 치러야 하는가

주변 사람이 없으면?

그때는 수표처럼 처리한다.

- 받은 것으로 표시한다.
- 하지만 바로 쓸 수는 없다.
- 나중에 외부 확인이 끝나면 쓸 수 있다.
- 문제가 있으면 취소된다.

이 구조는 일반인이 이미 알고 있는 결제 경험과 비슷하다.

## 14. 최종 결론

ShakeCheck의 check 무결성은 아래 조건에서 유지된다.

```text
CryptoValid
and BalanceHeld
and NonceUnique
and PhysicalConsistent
and SociallyIndependent
and EV_attack < 0
```

일반 사회에서 완전무결성이 존재한다고 말하려면 표현을 정확히 해야 한다.

틀린 표현:

> 어떤 상황에서도 절대 깨지지 않는다.

맞는 표현:

> 정상 사회 조건에서 위조 거래가 최종 정산까지 통과할 확률은 실질적으로 0에 가까워지고, 공격자의 기대이익은 음수가 되며, 정직한 거래는 witness가 있으면 즉시 확정되고 witness가 없으면 보류 후 확정된다.

이 정의라면 ShakeCheck의 무결성은 신용카드나 수표보다 더 투명한 수학적 조건으로 설명할 수 있다.

## 15. 계산용 기본 파라미터 v0

이제 실제 운영 가능한 숫자를 넣는다. 아래 값은 `서비스 출시 초기`, `공격 데이터가 충분하지 않은 상태`, `무결성 주장을 과장하지 않아야 하는 상태`를 전제로 한 보수적 시작값이다.

값의 단위는 `V`로 둔다. `1 V`는 시스템이 정의하는 기준 가치 단위이며, 이해를 돕기 위해 소액 결제 기준에서는 `1 USD 상당`으로 생각할 수 있다. 실제 토큰 가격이나 법정통화 환산값은 별도 경제 설계에서 정해야 한다.

| 변수 | 시작값 | 의미 |
| --- | ---: | --- |
| `p_bad` | 1%~30% | 주변 후보 cluster 중 공격자/공모자 비율 |
| `m_eff` | 0~5 | 실효 독립 witness 수 |
| `κ` | 4.0 | 위치/기기 무결성 부족 시 threshold 증가 강도 |
| `B_loss` | 0.25 V | 거래 1건당 허용 가능한 기대 손실 예산 |
| `γ` | 20 | 반복 공격을 고려한 보증금 안전계수 |
| `T_default` | 15분~24시간 | 보류 거래 외부 인정 대기 시간 |

중요한 원칙:

- `p_bad`는 사람 수가 아니라 독립 cluster 기준이다.
- `m_eff`는 raw 기기 수가 아니다.
- `L_max`는 시스템 초기에 낮게 시작하고, 데이터가 쌓이면 계정 신뢰도에 따라 올린다.

## 16. `p_bad`별 위조 성공 확률

기본식:

```text
P_fake = p_bad^m_eff
```

아래 표는 witness가 실제로 독립적일 때의 이론값이다.

| `p_bad` | `m_eff=1` | `m_eff=2` | `m_eff=3` | `m_eff=4` | `m_eff=5` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1% | 1.0000% | 0.0100% | 0.0001% | 0.000001% | 0.00000001% |
| 5% | 5.0000% | 0.2500% | 0.0125% | 0.0006% | 0.00003% |
| 10% | 10.0000% | 1.0000% | 0.1000% | 0.0100% | 0.0010% |
| 20% | 20.0000% | 4.0000% | 0.8000% | 0.1600% | 0.0320% |
| 30% | 30.0000% | 9.0000% | 2.7000% | 0.8100% | 0.2430% |
| 50% | 50.0000% | 25.0000% | 12.5000% | 6.2500% | 3.1250% |

그래프:

```text
p_bad=10%
m=1  10.000% |■■■■■■■■■■
m=2   1.000% |■
m=3   0.100% |▏
m=4   0.010% |·
m=5   0.001% |·

p_bad=30%
m=1  30.000% |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
m=2   9.000% |■■■■■■■■■
m=3   2.700% |■■■
m=4   0.810% |■
m=5   0.243% |▎
```

해석:

- 일반 사회에서 공격자/공모자 비율이 `10%` 이하이고, `m_eff >= 3`이면 위조 성공 확률은 `0.1%` 이하로 내려간다.
- `p_bad = 30%`처럼 주변 후보의 3분의 1이 공모자인 극단 상황에서는 `m_eff = 3`이 부족하다.
- 따라서 고위험 지역 또는 clique 의심 환경에서는 `m_eff >= 5` 또는 merchant/hub anchor가 필요하다.

목표 위조 확률별 필요한 `m_eff`:

| `p_bad` | `P_fake <= 0.1%` | `P_fake <= 0.01%` | `P_fake <= 0.001%` |
| ---: | ---: | ---: | ---: |
| 1% | 2 | 2 | 3 |
| 5% | 3 | 4 | 4 |
| 10% | 3 | 4 | 6 |
| 20% | 5 | 6 | 8 |
| 30% | 6 | 8 | 10 |
| 50% | 10 | 14 | 17 |

결론:

> ShakeCheck가 `m_eff=3`을 기본값으로 쓸 수 있는 조건은 `p_bad <= 10%`인 정상 사회 환경이다. 공모 가능성이 큰 환경에서는 자동으로 Level을 낮추거나 더 많은 witness/anchor를 요구해야 한다.

## 17. `I_devloc` 점수별 threshold 증가량

위치/기기 무결성 점수는 승인 threshold에 직접 반영한다.

기본식:

```text
Θ'_tx = Θ_tx + κ(1 - I_devloc)
```

`κ = 4.0`일 때:

| `I_devloc` | 상태 해석 | `ΔΘ = 4(1-I_devloc)` |
| ---: | --- | ---: |
| 1.0 | 완전 정상 | 0.0 |
| 0.9 | 매우 양호 | 0.4 |
| 0.8 | 양호 | 0.8 |
| 0.7 | Level 1 최소권 | 1.2 |
| 0.6 | Level 2 최소권 | 1.6 |
| 0.5 | Level 3/4 최소권 | 2.0 |
| 0.4 | 의심 | 2.4 |
| 0.3 | 고위험 | 2.8 |

그래프:

```text
I_devloc 1.0  ΔΘ 0.0 |
I_devloc 0.8  ΔΘ 0.8 |■■
I_devloc 0.6  ΔΘ 1.6 |■■■■
I_devloc 0.5  ΔΘ 2.0 |■■■■■
I_devloc 0.3  ΔΘ 2.8 |■■■■■■■
```

운영 규칙:

- `I_devloc >= 0.7`: 즉시 승인 후보
- `0.6 <= I_devloc < 0.7`: merchant/hub 보조 필요
- `0.5 <= I_devloc < 0.6`: 보류 승인만 허용
- `I_devloc < 0.5`: 신규성 채굴 보상 없음, 고액 거래 금지, 추가 검증 필요

이 규칙은 Pokémon GO식 anti-spoofing 원칙을 결제망에 맞춘 것이다. GPS 하나가 아니라 기기 무결성, 위치 일관성, 이동 경로, radio 근접성을 합쳐서 계산한다.

## 18. Level별 `L_max` 금액 한도 v0

거래 한도는 기대 손실 예산으로부터 정한다.

기본식:

```text
ExpectedLoss = L * P_final_fraud
```

시스템이 거래 1건당 허용하는 기대 손실을 `B_loss = 0.25 V`로 두면:

```text
L_max = B_loss / P_final_fraud
```

초기 보수적 가정:

| Level | 상태 | 보수적 `P_final_fraud` | `L_max = 0.25 / P` | 권장 v0 한도 |
| --- | --- | ---: | ---: | ---: |
| Level 1 | witness 3+ 즉시 승인 | 0.10% | 250 V | 100~250 V |
| Level 2 | witness 1~2 + anchor | 0.50% | 50 V | 25~50 V |
| Level 3 | 온라인 보류 정산 | 2.00% | 12.5 V | 5~12.5 V |
| Level 4 | 온라인 1:1 조건부 수취 | 최종 사용 전 보류 | 사용 가능 한도 0 V | pending claim 1~25 V |

중요:

- Level 4의 `pending claim 1~25 V`는 수신자가 볼 수 있는 청구권 한도다.
- Level 4에서는 settlement 전 `available balance`가 증가하지 않는다.
- 따라서 Level 4의 최종 사용 가능 한도는 `0 V`가 맞다.

한도 증가 조건:

```text
L_user = L_max(Level) * Trust(sender) * Trust(receiver) * min(1, I_devloc / I_min)
```

여기서:

- `Trust(sender), Trust(receiver) ∈ [0.2, 3.0]`
- 신규 계정은 `0.2~0.5`
- 정상 장기 계정은 `1.0`
- 높은 신뢰 계정은 최대 `3.0`

결론:

> 출시 초기에는 ShakeCheck를 고액 결제망으로 주장하면 안 된다. 먼저 1~250 V 범위의 소액/중소액 결제에서 무결성을 증명해야 한다.

## 19. `EV_attack < 0`이 되는 보증금과 패널티

공격 기대값:

```text
EV_attack = L * P_success - C_attack - P_detect * Penalty
```

보수적으로 `C_attack = 0`이라고 두면, 필요한 최소 패널티는:

```text
Penalty_min = L * P_success / P_detect
```

반복 공격과 모델 오차를 고려해 안전계수 `γ = 20`을 적용하면:

```text
Bond_min = γ * L * P_success / P_detect
```

초기 권장값:

| Level | 기준 한도 `L` | `P_success` | `P_detect` | `Bond_min = 20LP/Pd` |
| --- | ---: | ---: | ---: | ---: |
| Level 1 | 250 V | 0.10% | 80% | 6.25 V |
| Level 2 | 50 V | 0.50% | 60% | 8.33 V |
| Level 3 | 12.5 V | 2.00% | 40% | 12.5 V |
| Level 4 pending | 25 V | 3.00% | 30% | 50 V |

해석:

- Level 1은 witness가 강하므로 낮은 보증금으로도 공격 기대값을 음수로 만들 수 있다.
- Level 4는 외부 인정이 없으므로 pending claim 한도보다 큰 보증금 또는 강한 계정 신뢰가 필요하다.
- 따라서 신규 계정의 Level 4 pending 한도는 1~5 V 정도로 낮게 시작해야 한다.

실제 운영식:

```text
RequiredBond(tx) = γ * amount * P_success(Level, risk) / P_detect(account, device)
```

승인 조건에 추가:

```text
BondAvailable(sender) >= RequiredBond(tx)
```

또는 보증금이 부족하면:

```text
amount <= L_max_reduced
```

## 20. 보류 거래 만료 시간과 실패율

온라인 1:1 또는 Level 3 거래는 외부 인정이 붙을 때까지 기다린다. 외부 인정 도착을 Poisson 과정으로 단순화하면:

```text
P_expire(T) = exp(-λT)
```

여기서:

- `λ`: 시간당 외부 인정 도착률
- `T`: 대기 시간

목표 실패율 `q` 이하로 만들려면:

```text
T >= -ln(q) / λ
```

계산 결과:

| 환경 | `λ` 외부 인정/시간 | 실패율 10% 이하 | 실패율 5% 이하 | 실패율 1% 이하 |
| --- | ---: | ---: | ---: | ---: |
| 도시 보통 | 12/h | 11.5분 | 15.0분 | 23.0분 |
| 소형 상권 | 3/h | 46.1분 | 59.9분 | 92.1분 |
| 농어촌 거점 | 1/h | 138.2분 | 179.7분 | 276.3분 |
| 저밀도 개인거래 | 0.2/h | 690.8분 | 898.7분 | 1381.6분 |

운영 규칙:

- 도시/상권: `15~60분` 보류면 충분
- 농어촌 거점: `3~5시간` 보류 필요
- 저밀도 개인거래: `12~24시간` 보류가 현실적

Level별 권장 만료:

| Level | 권장 만료 시간 | 수신자 사용 가능성 |
| --- | ---: | --- |
| Level 1 | 즉시~5분 | 즉시 사용 가능 |
| Level 2 | 5~30분 | 대부분 즉시 또는 짧은 보류 |
| Level 3 | 1~6시간 | 확정 전 제한적 표시 |
| Level 4 | 12~24시간 | pending claim만 표시 |

## 21. 지역별 안전 구간

기존 인구밀도 검증 문서와 결합하면 다음 결론이 나온다.

| 지역 유형 | 가능한 기본 Level | 안전 조건 | 권장 한도 |
| --- | --- | --- | ---: |
| 초고밀 도심 core | Level 1 | `m_eff>=3`, `I_devloc>=0.7` | 100~250 V |
| 서울 평균급 도시 | Level 1~2 | 시간/장소에 따라 변동 | 25~250 V |
| 소형 상권/캠퍼스 | Level 2 | anchor 필요 | 25~50 V |
| 농어촌 거점 | Level 2~3 | hub 또는 수시간 보류 | 5~50 V |
| 농어촌 일반 P2P | Level 3~4 | 온라인 hold, 긴 보류 | 1~25 V pending |
| 미국 중부 저밀도 | Level 3~4 | Starlink/셀룰러 백홀, 긴 보류 | 1~25 V pending |

지역별 결론:

- 도시에서는 `완료형 결제`를 주장할 수 있다.
- 농어촌과 저밀도 지역에서는 `조건부 수취 + 후행 확정`을 주장해야 한다.
- 외부 인정 없는 1:1 거래는 무결한 최종 결제가 아니라 무결한 `청구권 생성`이다.

## 22. 무결성 주장 가능 문장

이제 ShakeCheck가 주장할 수 있는 문장은 다음이다.

> ShakeCheck check는 정상 사회 조건에서 양자내구성 서명, 잔액 hold, nonce 유일성, 위치/기기 무결성 점수, 실효 witness 독립성, 공격 기대값 음수 조건을 동시에 만족할 때 최종 무결성을 가진다.

Level별로 더 정확히 쓰면:

1. `Level 1`: 주변 독립 witness가 충분하므로 소액~중소액 거래의 즉시 무결성을 주장할 수 있다.
2. `Level 2`: merchant/hub anchor가 붙으면 도시 외곽과 거점 지역에서도 조건부 즉시 무결성을 주장할 수 있다.
3. `Level 3`: 외부 인정 전에는 보류 상태이며, 인정 후 최종 무결성을 주장할 수 있다.
4. `Level 4`: 외부 인정 없는 온라인 1:1 거래는 최종 결제가 아니라 양측 서명과 잔액 hold로 보호되는 조건부 청구권이다.

한 문장 결론:

> ShakeCheck의 완전무결성은 “모든 상황에서 즉시 완료”가 아니라 “각 환경에 맞는 Level에서 공격 기대값을 음수로 만들고, 최종 사용 가능 잔액은 충분한 외부 인정 이후에만 증가시키는 것”으로 성립한다.

## 23. 최종 결론 v1

실제 파라미터를 넣어 계산하면, ShakeCheck는 다음 조건에서 논리적으로 무결성을 주장할 수 있다.

```text
CryptoValid(tx)
and BalanceHeld(tx)
and NonceUnique(tx)
and I_devloc >= I_min(Level)
and m_eff >= m_min(Level)
and amount <= L_max(Level, Trust, I_devloc)
and BondAvailable >= RequiredBond(tx)
and EV_attack < 0
```

지역별로는 다음이 최종 결론이다.

- 고밀도 도심: `Level 1`, 100~250 V까지 즉시 무결성 주장 가능
- 도시 평균/소형 상권: `Level 1~2`, 25~250 V 범위에서 조건부 가능
- 농어촌 거점: `Level 2~3`, 5~50 V 범위에서 보류/anchor 기반 가능
- 저밀도 P2P: `Level 3~4`, 1~25 V의 조건부 청구권으로만 가능

따라서 ShakeCheck가 일반 사회에서 무결성을 가진다고 주장하려면, 반드시 아래 문장을 함께 붙여야 한다.

> 최종 사용 가능 잔액은 충분한 witness, anchor, committee, 또는 settlement 인정 이후에만 증가한다.

이 조건을 지키면 외부 witness가 부족한 환경에서도 시스템은 무너지지 않는다.  
단, 빠른 결제 경험은 지역과 Level에 따라 달라진다.

## 24. 보증자/목격자 기반 한도 확장

외부 witness가 부족한 환경에서 한도를 늘리는 방법은 있다.  
다만 보증자를 단순히 `믿을 만한 사람`으로 두면 안 된다. 보증자는 거래 실패 시 자기 자산이 먼저 몰수되는 `underwriter`로 정의해야 한다.

보증자 포함 무결성 조건:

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

보증 점수:

```text
GuaranteeScore(tx) =
  Σ_(g∈G) GuaranteeLimit_g
    * Independence(g, receiver)
    * Diversity_g
    * Trust_g
```

보증자별 한도:

```text
GuaranteeLimit_g = min(
  α * LockedBond_g,
  β * Capital_g * Trust_g,
  γ * RemainingExposure_g,
  δ * Independence(g, receiver) * Capital_g
)
```

공모 방지 조건:

```text
Gain_R + Gain_G
<
P_detect * (Slash_G + Penalty_R)
+ ReputationLoss_G
+ FutureFeeLoss_G
```

이 부등식이 성립하면 보증자와 수신자가 협력해도 평균적으로 손해다.

초기 한도 확장 범위:

| 기본 상태 | 보증자 없음 | 보증자 1명 | 보증자 2명 이상 |
| --- | ---: | ---: | ---: |
| Level 2 | 25~50 V | 50~150 V | 150~500 V |
| Level 3 | 5~12.5 V | 25~75 V | 75~250 V |
| Level 4 pending | 1~25 V pending | 10~50 V partially available | 50~150 V partially available |

단, 이 표는 아래 조건에서만 유효하다.

1. 보증금이 실제로 잠긴다.
2. 보증자와 수신자의 독립성 `>= 0.7`이다.
3. 보증자 집중도 제한을 만족한다.
4. 보증자 전체 노출액이 한도 안에 있다.
5. `EV_collusion < 0`이 성립한다.

결론:

> 보증자 모델은 저밀도/저 witness 환경에서 한도를 늘릴 수 있다. 하지만 보증자는 신뢰 표식이 아니라 자기 자산을 위험에 놓는 책임 주체여야 한다.

## 25. 채굴 무결성 추가 조건

채굴은 결제와 분리한다. 결제 check는 돈을 안전하게 이동시키기 위한 검증이고, 채굴 Shake는 새로운 독립 cluster 간 물리적 링크를 만들기 위한 게임형 증명이다.

채굴 보상 조건:

```text
MintReward(shake) iff
  ValidChallenge(challenge_id)
  and ValidShake(proof)
  and MiningScore >= Score_min
  and NotDuplicate(shake)
  and NotCliqueFarm(shake)
  and RewardCapsNotExceeded(account, cluster, cell)
```

채굴 공격 방어 조건:

```text
EV_farm_repeated_clique < EV_honest_new_shake
```

즉, 같은 사람들끼리 반복하는 채굴 농장보다, 실제로 새로운 장소와 사람을 찾아 움직이는 정직한 Shake가 더 유리해야 한다.

채굴 경제의 최종 원칙:

> 신규 발행은 초기 성장기에 크고, 유지기에는 자연 손실, 수수료 burn, 보안 예산만 보충하는 수준으로 제한한다.

추가 유지 조건:

```text
AnnualMiningPool =
  U * tx_per_user_day * 365
  * (avg_amount * f_rate + f_fixed)
  * mining_share
```

장기 공급 조건:

```text
Mint_new <= Burn + Lost
```

즉, 거래 수수료가 늘수록 채굴 보상 풀은 커지지만, 장기 신규 발행은 burn과 자연 손실을 넘지 않아야 한다.

고정형 PC 보상은 별도 조건을 갖는다.

```text
StationaryReward(node) iff
  ValidServiceProof(node)
  and RoleRegistered(node)
  and RewardCapsNotExceeded(node, owner_cluster, cell)
  and NotSybilNodeFarm(node)
```

고정형 PC는 `Proof-of-Shake`를 대체하지 않는다.  
움직이는 모바일 기기는 새로운 link를 만들고, 고정형 PC는 정산/검증/저장/relay/anchor 서비스를 제공한다.

## 26. 대규모 고정 인프라 사업자 권한 제한 조건

대규모 고정 인프라 사업자는 유동성, 법정화폐 gateway, custody, merchant settlement 역할을 할 수 있다.  
하지만 사업자 보유량이 ShakeCheck의 신뢰 원천이 되면 안 된다.

이 사업자는 별도 합의 계층이 아니라 다음의 거대화된 형태로 본다.

```text
ScaledOperator =
  ScaledStationaryNode
  + CustodialVault
  + LiquidityDesk
  + FiatGateway
```

제한 조건:

```text
OperatorBalance does not increase ConsensusPower
InternalOperatorTrade != ProofOfShake
CustomerDeposits cannot be used as GuarantorBond
OperatorOwnedCapitalVault may be used as GuarantorBond only if opt-in
```

대규모 사업자 포함 무결성 조건:

```text
IntegrityWithScaledOperator(tx) =
  Integrity(tx)
  and NotInternalWashMining(tx)
  and CustomerAssetsSegregated(operator)
  and ProofOfReservesValid(operator)
```

핵심 원칙:

> 대규모 고정 인프라 사업자는 ShakeCheck의 시장 인프라일 수는 있지만, ShakeCheck의 합의, 채굴, personhood, 자동 보증자가 될 수 없다.
