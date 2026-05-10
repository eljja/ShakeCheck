# Android BLE Spike 계획

목표: Android에서 실제 BLE scan을 시작하기 전에, 수집 데이터가 ShakeCheck privacy 계약을 깨지 않도록 adapter 구조를 먼저 고정한다.

## 흐름

```text
BLE scan window
-> BleObservation local-only
-> BleScanSummary
-> AndroidRawContext
-> AndroidContextAdapter.summarize()
-> LocalContextSummaryDto
-> SDK proof request
```

## 금지

- BLE MAC 주소를 proof에 넣기
- Wi-Fi BSSID/SSID를 proof에 넣기
- raw GPS trace를 proof에 넣기
- Android advertising id를 device id로 쓰기
- background scan을 항상 가능하다고 가정하기

## 1차 측정값

Android spike에서 먼저 측정할 값:

| 항목 | 이유 |
|---|---|
| scan window별 observation count | witness 가능성 추정 |
| vendor bucket 다양성 | RF entropy 계산 |
| RSSI spread | 근접성 보조 |
| foreground/background 차이 | UX 설계 |
| 배터리 사용량 | 상시 scan 금지 기준 |
| 권한 거절률 | fallback UX 필요성 |

## 성공 기준

1. raw observation이 proof envelope에 들어가지 않는다.
2. `LocalContextSummaryDto.validatePublicSafe()`가 raw marker를 거부한다.
3. foreground scan에서 최소한 context summary를 안정적으로 생성한다.
4. background scan이 불안정하면 QR/NFC/pending flow로 자연스럽게 후퇴한다.

