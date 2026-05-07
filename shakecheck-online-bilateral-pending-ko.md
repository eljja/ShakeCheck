# ShakeCheck 온라인 1:1 보류 거래 메커니즘

작성일: 2026-05-06  
관련 문서:
- `shakecheck-global-operability-architecture-ko.md`
- `shakecheck-density-scenario-validation-ko.md`

## 1. 목적

이 문서는 `주변 witness`, `merchant/hub`, `committee`가 즉시 붙지 않는 상황에서도 온라인 상태의 송신자와 수신자가 1:1 거래를 시작할 수 있게 만드는 메커니즘을 정의한다.

완전 오프라인 결제는 범위에서 제외한다.  
전제는 `송신자와 수신자 모두 온라인`이며, 최소한 네트워크에 거래 intent와 잔액 hold를 제출할 수 있어야 한다.

## 2. 결론

온라인 1:1 거래는 `즉시 완료 거래`가 아니라 `조건부 수취 거래`로 정의해야 한다.

가장 현실적인 구조는 다음이다.

1. 송신자와 수신자가 같은 거래 intent에 양자내구성 서명
2. 송신자 잔액을 즉시 hold
3. 수신자는 `pending balance`만 받음
4. 나중에 외부 인정이 붙으면 capture
5. settlement 이후에만 수신자가 완전 사용 가능 잔액을 얻음

즉, 카드의 `authorization/capture/settlement`와 수표의 `조건부 입금/반환 위험`을 결합한 구조다.

## 3. 카드 결제에서 가져올 점

카드 결제는 보통 아래 단계로 나뉜다.

1. `authorization`: 발급사가 금액 사용 가능성을 확인하고 한도를 잡음
2. `capture`: 가맹점/매입사가 승인된 금액을 실제 청구
3. `clearing/settlement`: 네트워크와 은행 간 정산

ShakeCheck에 대응시키면:

| 카드 결제 | ShakeCheck |
| --- | --- |
| authorization | 송신자 잔액 hold |
| capture | 외부 인정 후 수신자 청구 확정 |
| settlement | 원장 확정 및 사용 가능 잔액 반영 |

중요한 점은 authorization 시점에 돈이 최종 이동하지 않는다는 것이다. ShakeCheck도 외부 witness가 없는 1:1 거래에서는 돈을 바로 최종 이동시키면 안 된다.

## 4. 수표에서 가져올 점

수표는 수취자가 은행에 맡기면 잔액에 표시될 수 있지만, 실제로는 지급은행 확인과 반환 위험이 남아 있다. 그래서 은행은 위험이 있으면 hold 기간을 늘린다.

ShakeCheck에 대응시키면:

| 수표 처리 | ShakeCheck |
| --- | --- |
| 수표 입금 | 수신자 pending balance 증가 |
| 지급은행 확인 | 송신자 hold와 nonce 유일성 확인 |
| 반환/부도 | 거래 만료, 취소, 분쟁 |
| 최종 가용 | settlement 후 available balance 전환 |

이 구조의 핵심은 `받았다고 표시`와 `완전히 쓸 수 있음`을 분리하는 것이다.

## 5. 상태 모델

정상 경로:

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

상태 의미:

| 상태 | 의미 |
| --- | --- |
| `Draft` | 한쪽이 거래 intent를 생성 |
| `BilateralSigned` | 송신자와 수신자가 같은 intent에 서명 |
| `SenderHold` | 송신자 잔액이 잠김 |
| `AwaitingExternalRecognition` | 외부 인정 대기 |
| `Recognized` | witness/anchor/committee/settlement layer가 거래를 인정 |
| `Captured` | 수신자 청구권이 확정 |
| `Settled` | 원장에 최종 반영 |
| `Expired` | 인정 시간 초과 |
| `Reversed` | 중복 사용, hold 실패, 위험 초과로 취소 |
| `Disputed` | 양측 또는 네트워크가 분쟁 상태로 전환 |

## 6. 메시지 구조

거래 intent:

```text
tx_intent = {
  chain_id,
  sender_account,
  receiver_account,
  amount,
  fee_policy,
  nonce,
  expiry_time,
  risk_class,
  sender_device_id_commitment,
  receiver_device_id_commitment,
  device_attestation_digest,
  location_time_digest,
  prior_context_digest
}
```

서명:

```text
sig_sender   = ML-DSA.Sign(sender_key, tx_intent)
sig_receiver = ML-DSA.Sign(receiver_key, tx_intent)
```

거래 제출:

```text
bilateral_tx = {
  tx_intent,
  sig_sender,
  sig_receiver
}
```

## 7. 잔액 처리

송신자:

```text
available_sender -= amount
held_sender += amount
```

수신자:

```text
pending_receiver += amount
```

외부 인정 후:

```text
pending_receiver -= amount
capturable_receiver += amount
```

settlement 후:

```text
held_sender -= amount
capturable_receiver -= amount
available_receiver += amount
```

취소 또는 만료:

```text
held_sender -= amount
available_sender += amount
pending_receiver -= amount
```

## 8. 외부 인정 방식

온라인 1:1 거래는 아래 중 하나가 붙으면 `Recognized`가 된다.

1. `late witness`: 거래 후 일정 시간 안에 주변 witness가 추가 서명
2. `merchant/hub anchor`: 지역 anchor가 송신자 hold와 수신자 claim을 인정
3. `settlement committee`: nonce 유일성, hold 유효성, 위험 점수를 확인
4. `network propagation`: 일정 시간 동안 충돌 거래가 관측되지 않음

인정 조건:

```text
Recognize(tx) iff
  HoldValid(tx)
  and NonceUnique(tx)
  and SignatureValid(tx)
  and RiskScore(tx) <= R_max
```

위치/기기 무결성은 다음처럼 반영한다.

```text
RiskScore(tx) = R_base + R_location + R_device + R_behavior + R_counterparty
```

## 9. 이중지불 억제

외부 witness 없이 1:1 거래를 허용하면 가장 큰 위험은 이중지불이다.

필수 방어:

1. 송신자 nonce는 단조 증가 또는 UTXO형 일회성 입력이어야 한다.
2. `SenderHold`가 실패하면 거래는 즉시 무효다.
3. 같은 잔액 또는 같은 nonce를 쓰는 거래가 둘 이상 나오면 먼저 `Recognized`된 거래만 유효하다.
4. 반복 만료, 반복 취소, 충돌 거래 제출은 계정 리스크를 올린다.
5. `BilateralPending` 거래 금액은 계정 신뢰도와 과거 실패율에 따라 제한한다.

단순 판정식:

```text
L_max_bilateral = B_base * Trust(sender) * Trust(receiver) * I_devloc
```

여기서:

- `B_base`: 시스템 기본 한도
- `Trust(sender)`: 송신자 신뢰도
- `Trust(receiver)`: 수신자 신뢰도
- `I_devloc`: 기기/위치 무결성 점수

## 10. GPS spoofing 방어 적용

온라인 1:1 거래에서 위치 조작은 특히 위험하다. 외부 witness가 없기 때문이다.

적용 규칙:

1. GNSS 좌표만으로 승인하지 않는다.
2. Android mock location, Play Integrity, iOS App Attest/DeviceCheck를 리스크 점수에 넣는다.
3. 이동 속도, 시간대, 셀룰러/Wi-Fi/GNSS 일관성을 본다.
4. teleport 또는 비현실적인 이동은 `RiskScore`를 크게 올린다.
5. `RiskScore`가 높으면 즉시 승인 금지, 한도 축소, 추가 witness 요구, 보상 제외를 적용한다.

## 11. 사용자 경험

수신자가 보는 상태는 세 가지로 나눠야 한다.

| UI 상태 | 의미 |
| --- | --- |
| `받는 중` | 양측 서명 완료, 송신자 hold 대기 |
| `보류됨` | 송신자 hold 완료, 외부 인정 대기 |
| `사용 가능` | settlement 완료 |

중요한 점:

- `보류됨` 금액은 잔액에 표시할 수 있다.
- 하지만 재송금, 인출, 고액 결제에는 사용할 수 없어야 한다.
- 사용자는 만료 시간과 실패 가능성을 볼 수 있어야 한다.

## 12. 적용 위치

이 메커니즘은 아래 상황에 적용한다.

- 저밀도 지역에서 주변 witness가 없는 P2P
- merchant/hub가 없는 개인 간 거래
- witness는 나중에 붙을 수 있지만 지금은 부족한 경우
- Starlink/셀룰러 백홀은 있지만 현장 주변인은 없는 경우

적용하지 말아야 하는 경우:

- 완전 오프라인
- 고액 거래
- 기기/위치 무결성이 낮은 계정
- 송신자 신뢰도 또는 잔액 hold 가능성이 낮은 계정

## 13. 최종 판단

온라인 1:1 거래는 ShakeCheck의 저밀도 커버리지를 크게 높일 수 있다.  
다만 이것은 `즉시 결제 완료`가 아니라 `조건부 청구권 생성`이다.

따라서 제품 문구도 명확해야 한다.

- `Level 1`: 결제 완료
- `Level 2`: 조건부 즉시 승인
- `Level 3`: 보류 후 확정
- `Level 4`: 1:1 조건부 수취

이 구분을 지키면 ShakeCheck는 오프라인 전제를 버리면서도, 낮은 인구밀도와 낮은 사용량 환경에서 기능적으로 동작할 수 있다.

## 14. 참고 자료

1. Stripe Docs, `Place a hold on a payment method`.  
   https://docs.stripe.com/payments/place-a-hold-on-a-payment-method
2. Stripe, `Credit card payment authorization and transaction settlement process`.  
   https://stripe.com/us/resources/more/credit-card-payment-authorization-and-transaction-settlement-process
3. U.S. Treasury Bureau of the Fiscal Service, `How CAS Works`.  
   https://fiscal.treasury.gov/payments-to-government/card-acquiring-service-cas/how-cas-works
4. OCC, `I deposited a check. When will my funds be available?`  
   https://www.bankcustomer.gov/help-topics/bank-accounts/funds-availability/funds-availability-check.html
5. CFPB, `If I deposit a check into an ATM, are the funds available right away?`  
   https://www.consumerfinance.gov/ask-cfpb/if-i-deposit-a-check-into-an-atm-are-the-funds-available-right-away-en-1087/
6. Niantic, `Gameplay Fairness Policy`.  
   https://niantic.helpshift.com/hc/pt-br/6-pokemon-go/faq/39-gameplay-fairness-policy-1701994322/
7. Android Developers, `Play Integrity API`.  
   https://developer.android.com/google/play/integrity/overview
8. Apple Developer, `DeviceCheck and App Attest`.  
   https://developer.apple.com/documentation/devicecheck
