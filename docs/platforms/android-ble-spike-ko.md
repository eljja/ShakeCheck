# Android BLE Spike 계획

목표: Android에서 실제 BLE scan을 시작하기 전에, 수집 데이터가 ShakeCheck privacy 계약을 깨지 않도록 adapter 구조를 먼저 고정한다.

## 흐름

```text
BLE scan window
-> BleObservation local-only
-> BleScanSummary
-> AndroidRawContext
-> AndroidContextAdapter.summarize()
-> LocalContextSummaryDto + PhysicalAssuranceDto
-> SDK proof request
```

## 구현 파일

| 파일 | 역할 |
|---|---|
| `AndroidBleScanner.kt` | Android BLE scan window 구현 |
| `AndroidBlePermissionChecker.kt` | Android 버전별 BLE 권한 확인 |
| `BleObservation.kt` | local-only BLE 관측값 |
| `AndroidContextAdapter.kt` | Android raw context를 privacy-safe summary로 변환 |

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
| active challenge 성공률 | 릴레이 공격 저항도 추정 |
| scan window reliability | platform reliability 산출 |
| RSSI spread + vendor diversity | cluster confidence 보조 |

## PhysicalAssurance 산출 원칙

Android spike는 raw BLE 결과를 직접 proof에 넣지 않고 다음 요약값만 SDK로 넘긴다.

| 필드 | 산출 근거 | 주의 |
|---|---|---|
| `relayResistance` | RSSI spread, 관측 수, active challenge 성공 여부 | BLE만으로 1.0을 주지 않는다 |
| `clusterConfidence` | vendor bucket 다양성, RF entropy | 같은 사람 다중 기기와 가까운 군중을 구분하지 못하면 낮게 둔다 |
| `platformReliability` | 권한 상태, scan window 길이, foreground/background mode | background 관측은 낮게 둔다 |
| `hardwareBackedKey` | Android Keystore 사용 여부 | emulator/debug build에서는 낮게 둔다 |
| `activeChallenge` | 세션성 challenge 수행 여부 | 수동 scan보다 우선한다 |

## 성공 기준

1. raw observation이 proof envelope에 들어가지 않는다.
2. `LocalContextSummaryDto.validatePublicSafe()`가 raw marker를 거부한다.
3. foreground scan에서 최소한 context summary를 안정적으로 생성한다.
4. background scan이 불안정하면 QR/NFC/pending flow로 자연스럽게 후퇴한다.
5. BLE address는 salted/time-bucketed local hash로만 다루며 proof envelope에는 들어가지 않는다.
6. `PhysicalAssuranceDto`가 임계값 미만이면 SDK decision은 instant가 아니라 pending/fallback이어야 한다.

## 빌드 메모

이 repository에는 Gradle skeleton을 포함했다. 실제 Android 빌드는 Android SDK와 Gradle wrapper를 설치한 개발 환경에서 검증해야 한다.
