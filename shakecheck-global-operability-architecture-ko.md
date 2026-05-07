# ShakeCheck 전 세계 운영 가능형 아키텍처 메모

작성일: 2026-05-06  
관련 문서:
- `shakecheck-feasibility-memo-ko.md`
- `shakecheck-density-scenario-validation-ko.md`

## 1. 한 줄 결론

ShakeCheck는 `전 세계 어디서나 같은 방식`으로는 운영 불가능하다.  
하지만 `밀도`, `연결성`, `사용량`, `상점/허브 존재 여부`에 따라 운영 모드를 내리는 `적응형 다층 프로토콜`로 정의하면, `전 세계 어디서나 온라인 상태에서 어떤 형태로든 동작하는 결제 시스템`으로는 설계 가능하다.

중요한 단서는 다음이다.

1. `보안 수준`
2. `즉시성`
3. `탈중앙성`
4. `저밀도 지역 커버리지`

이 네 가지를 동시에 최대로 만족시킬 수는 없다.  
저밀도·저사용량으로 갈수록, ShakeCheck는 `즉시 승인형 witness 코인`에서 `온라인 보류 승인형 결제망` 쪽으로 성격이 바뀐다. 이 문서는 완전 오프라인 결제를 목표에서 제외한다.

## 2. 설계 원칙

이 문서에서 전제로 두는 원칙은 아래와 같다.

1. `주변 witness`가 많을수록 더 강한 승인 모드를 쓴다.
2. witness가 부족하면 `merchant/hub anchor` 또는 `GNSS/시간 증거`를 붙인다.
3. 그것도 부족하면 `일단 로컬 서명 후 나중에 정산`으로 내린다.
4. 외부 인정이 없는 온라인 1:1 거래는 `보류 승인`으로 만들고, 나중에 witness/anchor/committee 인정이 붙을 때까지 확정하지 않는다.
5. 즉, `모든 장소에서 같은 결제 경험`이 아니라 `모든 장소에서 다른 리스크 레벨의 결제 가능성`을 제공한다.

## 3. 핵심 변수

운영 모드를 결정하는 핵심 변수는 네 개다.

### 3.1 유효 공존 밀도

```text
ρ_eff = ρ_base * f_time * f_place * f_transient
```

- `ρ_base`: 지역 기본 인구밀도
- `f_time`: 시간대 보정
- `f_place`: 상권/역사/주거지/도로 중심 보정
- `f_transient`: 관광/이벤트/체류인구 보정

중요한 점은 `행정구역 평균 밀도`보다 `결제 시점의 미시 유동인구`가 중요하다는 것이다.

### 3.2 실효 witness 참여율

```text
p_e = p_device * p_app * p_radio * p_consent * p_independent
```

- `p_device`: 실제 주변에 휴대 중인 확률
- `p_app`: 앱 또는 프로토콜 참여 확률
- `p_radio`: BLE/Wi-Fi/UWB 사용 가능 확률
- `p_consent`: 프라이버시 동의 확률
- `p_independent`: 동일 person cluster 제거 후 독립 witness로 남는 확률

### 3.3 연결성 점수

```text
C_net ∈ [0, 1]
```

구성:

- 셀룰러
- Wi-Fi 백홀
- Starlink/NTN
- 지연 허용성

`C_net`은 즉시 settlement 가능성과 분쟁 증거 제출 가능성을 결정한다.

### 3.4 위치/기기 무결성 점수

```text
I_devloc ∈ [0, 1]
```

구성:

- 기기 무결성: 정상 앱, 정상 OS, 루팅/탈옥/에뮬레이터/후킹 위험
- 위치 무결성: mock location, teleport, 불가능한 이동 속도, GNSS/Wi-Fi/셀룰러 불일치
- 행동 무결성: 비정상 반복 루트, 희귀한 신규성 채굴 패턴, clique 반복

Pokémon GO식 방어에서 가져올 핵심은 `GPS를 GPS 하나로 검증하지 않는다`는 점이다. ShakeCheck도 위치값 자체가 아니라 `위치 주장에 붙는 리스크 점수`를 계산해야 한다.

### 3.5 로컬 신뢰 보강 수단

```text
A_local ∈ {none, merchant, hub, committee}
```

- `merchant`: 상점 단말
- `hub`: 마을/캠퍼스/역사/행사장 고정 witness
- `committee`: 제한된 지역 위원회형 anchor

저밀도 지역에서 이 값이 없으면 즉시 승인형 구조는 거의 성립하지 않는다.

## 4. Level 1~4 운영 모델

### 4.1 Level 1: Dense Ambient Instant

정의:

- 고밀도 지역
- 주변 독립 witness 충분
- 연결성 양호
- 즉시 승인 가능

권장 조건:

- `m_eff >= 3`
- `ρ_eff`가 대략 `10,000~12,000명/km²` 이상
- `C_net >= 0.6`
- `I_devloc >= 0.7`
- `GNSS/시간 보조` 가능하면 사용

결제 특성:

- 소액 결제는 즉시 승인
- witness 4~5 이상이면 중간 금액까지 확장 가능
- settlement는 후행 배치 가능

장점:

- 가장 ShakeCheck다운 형태
- 탈중앙성과 사용자 체감 속도가 가장 좋음

한계:

- 도시 core 이외엔 커버리지 좁음

대표 지역:

- 지하철역
- 대형 상권
- 업무지구
- 경기장/행사장

### 4.2 Level 2: Assisted Instant

정의:

- ambient witness는 부족하거나 불안정
- 대신 merchant/hub가 local anchor 역할
- 조건부 즉시 승인 가능

권장 조건:

- `m_eff >= 1~2`
- `A_local != none`
- `C_net >= 0.4`
- `I_devloc >= 0.6`
- `GNSS/시간 보조` 강하게 사용

결제 특성:

- 소액~중액 결제 가능
- merchant-present 결제에 적합
- pure P2P보다 상점 결제에서 훨씬 현실적

장점:

- 도시 외곽, 캠퍼스, 소형 상권, 관광지에 적용 가능
- 저밀도 문제를 어느 정도 완화

한계:

- 탈중앙성이 순수 ambient mode보다 약함
- merchant/hub에 대한 운영 신뢰가 일부 필요

대표 지역:

- 편의점
- 버스터미널
- 대학 캠퍼스
- 리조트/관광지

### 4.3 Level 3: Online Deferred Settlement

정의:

- witness 부족
- 온라인 상태이지만 외부 인정이 즉시 충분하지 않음
- 현장에서 최종성 확보 불가

권장 조건:

- `m_eff >= 0~1`
- `A_local`은 있으면 좋지만 필수는 아님
- `C_net >= 0.3`
- `I_devloc >= 0.5`
- 송신자/수신자 모두 온라인 서명 가능

결제 특성:

- 현장에서는 `pending approval`
- 일정 시간 뒤 witness, merchant/hub, committee, 또는 settlement layer가 인정하면 확정
- 고액보다는 소액 또는 보증금형 거래에 적합

장점:

- 농어촌, 미국 중부형 저밀도 지역까지 커버 가능
- 위성/Starlink는 이 레벨에서 settlement 업로드와 분쟁 증거 제출에 유용

한계:

- 이중지불 리스크가 상승
- 사용자 경험은 카드 즉시 승인과 다름

대표 지역:

- 농어촌
- 섬 지역
- 외곽 도로
- 저밀도 교외

### 4.4 Level 4: Online Bilateral Pending

정의:

- 극저밀도
- 온라인 상태
- 송신자와 수신자 외의 외부 witness/anchor가 없음
- 즉시 최종성은 없지만, 거래 의사와 잔액 잠금은 기록 가능

권장 조건:

- `m_eff = 0`
- `A_local = none`
- `C_net >= 0.3`
- `I_devloc >= 0.5`
- 송신자와 수신자가 서로의 거래 영수증에 양자내구성 서명

결제 특성:

- `수표`처럼 조건부 수취 상태로 시작
- `카드 authorization`처럼 송신자 잔액을 먼저 hold
- 외부 인정이 붙기 전까지 수신자는 완전 사용 가능 잔액으로 보지 않음
- 일정 시간 안에 외부 인정이 붙으면 capture/settlement
- 인정 실패, 중복 사용, 위조 위험이 발견되면 cancel/reverse

장점:

- 저밀도 지역에서도 온라인 1:1 거래를 시도할 수 있음
- 빠른 현장 최종성을 포기하는 대신 네트워크 전체 일관성을 유지

한계:

- 사용자 경험은 `완료`가 아니라 `보류`에 가깝다
- 수신자는 외부 인정 전까지 재사용/재송금이 제한된다

대표 지역:

- 주변 사람이 없는 저밀도 지역
- 상점/hub가 없는 개인 간 거래
- 외부 witness가 일시적으로 부족한 장소

## 5. Level별 비교표

| Level | 핵심 입력 | 승인 방식 | settlement | 허용 금액 성격 | 탈중앙성 | 리스크 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `ambient witness 3+` | 즉시 승인 | 후행 배치 | 소액 중심, 일부 중액 가능 | 높음 | 낮음 |
| 2 | `witness 1~2 + merchant/hub` | 조건부 즉시 승인 | 후행 배치 | 소액~중액 | 중간 | 중간 |
| 3 | `witness 0~1`, 온라인 외부 인정 대기 | 보류 승인 | 지연 settlement | 소액 중심 | 중간~낮음 | 중간~높음 |
| 4 | 온라인 1:1, 외부 없음 | 양자 서명 + 잔액 hold | 인정 후 capture | 초소액~소액 한정 | 낮음 | 높음 |

## 6. 위성/GNSS/Starlink의 역할

이전 논의를 반영하면, 위성 계층은 `witness 대체`가 아니라 `보조 계층`이다.

### 6.1 GNSS

역할:

- 시간 동기화
- 위치 무결성 보조
- 이상 이동 탐지
- replay/relay 완화

한계:

- 주변 독립 witness를 대신하지 못함
- 단독으로 `누가 근처에 있었는가`를 증명하지 못함

### 6.2 Galileo OSNMA

역할:

- GNSS 메시지 진위 검증
- 위치/시간 데이터 위조 저항 강화

가치:

- Level 2~3에서 `위치/시간 보조 증거`로 유용

### 6.3 Starlink / NTN

역할:

- 저밀도 지역의 백홀
- 지연 settlement 업로드
- 분쟁 증거 제출
- merchant/hub 연결성 보강

한계:

- 로컬 witness를 대신하지 못함
- 근접성 자체를 증명하지 못함

정리:

> GNSS는 `위치/시간 신뢰`, Starlink는 `연결성`, 로컬 witness는 `사람 근접성`을 담당한다.

## 7. GPS spoofing 방어 적용

Pokémon GO 같은 위치 기반 게임은 정확한 탐지 로직을 공개하지 않는다. 공개 정보로 확인 가능한 범위에서는 `위치 조작`, `비공식 클라이언트`, `서드파티 소프트웨어`, `비정상 backend 접근`을 제재 대상으로 두고, 경고/정지/종료 형태의 단계적 제재를 사용한다.

ShakeCheck에 적용할 원칙은 다음이다.

1. `GPS 좌표 단독 신뢰 금지`
- GNSS, Wi-Fi, 셀룰러, BLE/UWB, 속도, 시간, 과거 경로를 함께 본다.

2. `기기/앱 무결성 확인`
- Android Play Integrity, iOS App Attest/DeviceCheck 같은 플랫폼 attestation을 리스크 점수에 반영한다.
- 루팅, 탈옥, emulator, hook, mock location 징후는 `I_devloc`를 낮춘다.

3. `서버 행동 분석`
- teleport, 반복 clique, 과도한 신규성 채굴, 희귀한 동선 반복, 계정 간 동시 패턴을 장기 점수로 본다.

4. `제재보다 결제 권한 축소 우선`
- 게임은 계정 제재를 쓰지만 결제망은 바로 영구 차단보다 `한도 축소`, `보류 승인`, `보상 제외`, `추가 witness 요구`가 먼저다.

ShakeCheck의 위치 방어는 다음 식으로 승인 점수에 들어간다.

```text
S'_tx = S_tx * I_devloc
```

또는 더 보수적으로:

```text
Θ'_final = Θ_final + κ(1 - I_devloc)
```

즉, 위치/기기 무결성이 낮으면 점수가 깎이거나 요구 threshold가 올라간다.

## 8. 전 세계 운영 가능성 판정

질문을 정확히 다시 쓰면 다음과 같다.

> “낮은 인구밀도, 낮은 연결성, 낮은 사용량이 있어도 ShakeCheck가 기능적으로 동작할 수 있는가?”

답은 다음과 같다.

### 8.1 가능

- `기능적으로`는 가능
- 즉, 어느 지역에서도 `온라인 상태라면 어떤 레벨로든` 결제를 시도할 수 있는 프로토콜은 설계 가능

### 8.2 불가능

아래는 불가능하다.

- 전 세계 동일한 witness 규칙
- 전 세계 동일한 즉시성
- 전 세계 동일한 탈중앙성
- 전 세계 동일한 보안 강도
- 외부 인정 없는 1:1 거래의 즉시 최종성

즉, `기능 가능`과 `동일 품질 보장`은 다른 문제다.

## 9. 네 가지 기본 예시에 대입

### 9.1 세계 평균

권장 Level:

- 기본적으로 `Level 3`
- 외부 인정이 없으면 `Level 4`

이유:

- ambient 3 witness는 구조적으로 부족
- 도시 core를 제외하면 즉시 승인형이 안 맞음

### 9.2 서울 평균급 도시

권장 Level:

- 기본 `Level 1`
- 시간대/장소에 따라 `Level 2`

이유:

- 30m 반경과 충분한 참여율이 있으면 ambient witness가 가능
- 다만 주거지, 심야, 골목길은 Level 2로 떨어질 수 있음

### 9.3 농어촌

권장 Level:

- 기본 `Level 3`
- 거점 상점/공공시설이 있으면 `Level 2`

이유:

- ambient witness는 거의 불가능
- 허브형 anchor가 있어야 즉시성이 생김

### 9.4 미국 중부 저밀도

권장 Level:

- 기본 `Level 3`
- 외부 witness/hub가 없으면 `Level 4`

이유:

- 낮은 밀도뿐 아니라 자동차 중심 동선 때문에 ambient witness가 더 약함
- Starlink/NTN은 settlement 연결성에는 도움이 되지만 witness 부족을 해결하지는 못함

## 10. 실제 프로토콜 의사결정 규칙

가장 단순한 결정 엔진은 아래처럼 둘 수 있다.

```text
if m_eff >= 3 and C_net >= 0.6 and I_devloc >= 0.7:
    Level = 1
elif m_eff >= 1 and A_local != none and C_net >= 0.4 and I_devloc >= 0.6:
    Level = 2
elif C_net >= 0.3 and I_devloc >= 0.5:
    Level = 3
else:
    RejectOrManualReview
```

단, `Level 3` 안에서 외부 인정이 전혀 없으면 거래 상태는 `BilateralPending`으로 내려간다. 제품상으로는 Level 4로 표시할 수 있지만, 기술적으로는 온라인 보류 거래다.

금액 제한도 붙인다.

```text
L_max(Level 1) > L_max(Level 2) > L_max(Level 3) > L_max(Level 4)
```

그리고 위험 기반 threshold를 더한다.

```text
Θ_final = Θ(amount, risk) + penalty(Level)
```

여기서:

- `penalty(Level 1) = 0`
- `penalty(Level 2) > 0`
- `penalty(Level 3) >> 0`
- `Level 4`는 `즉시 승인`이 아니라 `잔액 hold + 외부 인정 대기` 중심

## 11. 온라인 1:1 Bilateral Pending 메커니즘

외부 witness가 없는 온라인 1:1 거래는 카드와 수표의 중간 형태로 설계한다.

카드에서 가져올 점:

- authorization과 settlement를 분리한다.
- 승인 시점에는 금액을 사용할 수 없게 hold한다.
- capture/settlement는 나중에 실행한다.

수표에서 가져올 점:

- 수취자는 처음부터 최종 현금을 받은 것이 아니라 조건부 청구권을 가진다.
- 지급 불능, 위조, 중복 제출이 드러나면 반환/취소될 수 있다.
- 은행이 위험하면 hold 기간을 늘리는 것처럼 ShakeCheck도 외부 인정 전 사용 가능성을 제한한다.

### 11.1 상태 전이

```text
Draft
  -> BilateralSigned
  -> SenderHold
  -> AwaitingExternalRecognition
  -> Recognized
  -> Captured
  -> Settled
```

실패 경로:

```text
AwaitingExternalRecognition
  -> Expired
  -> Reversed
  -> Disputed
```

### 11.2 거래 생성

송신자와 수신자는 온라인 상태에서 다음 메시지에 각각 서명한다.

```text
tx_intent = {
  sender_account,
  receiver_account,
  amount,
  nonce,
  expiry_time,
  device_attestation_digest,
  location_time_digest,
  risk_class
}
```

서명:

```text
sig_sender = Sign_sender(tx_intent)
sig_receiver = Sign_receiver(tx_intent)
```

두 서명이 모두 있으면 거래는 `BilateralSigned`가 된다.

### 11.3 잔액 hold

송신자 계정은 해당 금액을 즉시 잠근다.

```text
available_balance_sender -= amount
held_balance_sender += amount
```

이 단계가 없으면 같은 금액을 여러 수신자에게 동시에 보내는 이중지불이 가능해진다.

### 11.4 외부 인정 조건

외부 인정은 아래 중 하나로 충족된다.

- 나중에 주변 witness quorum이 붙음
- merchant/hub가 거래를 인정
- settlement committee가 송신자 hold와 nonce 유일성을 확인
- 충분한 네트워크 전파 후 충돌 거래가 없음

인정 조건:

```text
Recognize(tx) iff HoldValid(tx) and NonceUnique(tx) and RiskScore(tx) <= R_max
```

### 11.5 수신자 잔액 처리

수신자는 즉시 완전 잔액을 받지 않는다.

```text
pending_balance_receiver += amount
```

`Recognized` 이후:

```text
pending_balance_receiver -= amount
capturable_balance_receiver += amount
```

`Captured/Settled` 이후:

```text
capturable_balance_receiver -= amount
available_balance_receiver += amount
```

이 구조는 수표의 조건부 입금과 비슷하다. 사용자는 받은 금액을 볼 수 있지만, 위험이 사라지기 전까지는 재송금이나 인출이 제한된다.

### 11.6 만료와 취소

`expiry_time` 안에 외부 인정이 붙지 않으면:

```text
held_balance_sender -= amount
available_balance_sender += amount
pending_balance_receiver -= amount
```

단, 악의적 반복 만료는 계정 리스크를 올린다.

## 12. 제품 관점에서의 해석

이 구조를 제품으로 옮기면 사용자는 “항상 같은 결제”를 쓰는 것이 아니라, 사실상 네 가지 상태를 쓰게 된다.

1. `즉시 P2P 결제`
2. `상점 보조 결제`
3. `보류 후 확정 결제`
4. `온라인 1:1 조건부 수취`

이걸 숨기고 “하나의 코인”처럼 보이게 할 수는 있다.  
하지만 프로토콜 설계자는 내부적으로 이 차이를 명확히 분리해야 한다.

## 13. 최종 정리

ShakeCheck가 전 세계에서 버티려면, 이제 목표 문장을 바꿔야 한다.

기존 목표:

> “어디서나 주변 witness로 즉시 승인되는 코인”

수정 목표:

> “고밀도에서는 witness 기반 즉시 승인, 저밀도에서는 허브/위성/온라인 보류 정산을 혼합하는 적응형 결제 프로토콜”

이 목표로 바꾸면 다음이 가능해진다.

- 도시에서는 강한 현장성
- 농어촌에서는 최소 기능 유지
- 외부 witness가 없는 곳에서는 온라인 1:1 보류 거래로 완전 불능은 피함
- 위성/GNSS를 보조 계층으로 흡수 가능

반대로 이 목표 전환을 거부하면, ShakeCheck는 도시 core 전용 실험망 이상으로 확장되기 어렵다.

## 14. 바로 다음에 설계할 것

다음 단계 문서는 아래 순서가 맞다.

1. `Level 1~4별 허용 금액 한도표`
2. `merchant/hub anchor 프로토콜`
3. `GNSS/Starlink 보조 계층 메시지 구조`
4. `온라인 Bilateral Pending 이중지불 억제 규칙`
5. `사용자 UI: 승인 / 보류 / 확정 상태 전이`

## 15. 추가 참고 자료

1. Niantic, `Gameplay Fairness Policy`, GPS spoofing and unauthorized clients.  
   https://niantic.helpshift.com/hc/pt-br/6-pokemon-go/faq/39-gameplay-fairness-policy-1701994322/
2. Android Developers, `Play Integrity API`.  
   https://developer.android.com/google/play/integrity/overview
3. Android Developers, `Location.isMock()`.  
   https://developer.android.com/reference/android/location/Location
4. Apple Developer, `DeviceCheck and App Attest`.  
   https://developer.apple.com/documentation/devicecheck
5. Stripe Docs, `Place a hold on a payment method`.  
   https://docs.stripe.com/payments/place-a-hold-on-a-payment-method
6. U.S. Treasury Bureau of the Fiscal Service, `How CAS Works`, authorization and clearing/settlement.  
   https://fiscal.treasury.gov/payments-to-government/card-acquiring-service-cas/how-cas-works
7. OCC, `I deposited a check. When will my funds be available?`  
   https://www.bankcustomer.gov/help-topics/bank-accounts/funds-availability/funds-availability-check.html
8. CFPB, `If I deposit a check into an ATM, are the funds available right away?`  
   https://www.consumerfinance.gov/ask-cfpb/if-i-deposit-a-check-into-an-atm-are-the-funds-available-right-away-en-1087/
