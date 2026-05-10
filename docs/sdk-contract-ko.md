# ShakeCheck SDK 계약

## 목적

SDK는 Android, iOS, desktop, simulator가 공유하는 protocol core다.

## 핵심 객체

```text
DeviceBinding
LocalContextSummary
ShakeIntent
ShakeReceiptEnvelope
WitnessReceiptEnvelope
AuthConfidence
PaymentState
MiningState
PrivacyPolicy
```

## 공개 envelope 원칙

공개 envelope에는 다음이 들어갈 수 있다.

- event id
- purpose
- epoch
- rotating pseudonym
- nullifier
- context commitment
- score bucket
- witness receipt
- policy version

공개 envelope에는 다음이 들어가면 안 된다.

- raw GPS
- raw Wi-Fi/BLE identifiers
- stable device id
- social graph edge
- behavior trace

## Context Summary 원칙

플랫폼 앱은 raw sensor를 SDK receipt에 직접 넣으면 안 된다. Android/iOS/desktop adapter는 먼저 로컬에서 `RawObservation`을 만들고, 즉시 `LocalContextSummary`로 요약해야 한다.

```text
RawObservation
-> summarize_observation()
-> LocalContextSummary
-> create_proof_receipt()
```

`RawObservation`은 device memory 안에서만 허용된다. 공개 proof, log, settlement, analytics에는 `coarse_cell`, `time_bucket`, `rf_entropy_bucket`, `location_consistency`, `k_anonymity`만 들어갈 수 있다.

## 상태 전이

결제:

```text
Draft
-> BilateralSigned
-> PendingExternalRecognition
-> Captured
-> Settled
```

인증:

```text
AuthRequested
-> LocalContextChecked
-> WitnessChecked
-> ConfidenceIssued
-> Expired
```

채굴:

```text
ChallengeSeen
-> ShakeSubmitted
-> DuplicateChecked
-> RewardCapped
-> RewardFinalized
```
