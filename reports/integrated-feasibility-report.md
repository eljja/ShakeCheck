# ShakeCheck 통합 가능성 검증 리포트

runs: `300`
seed: `20260522`

## 1. 요약 지표

| 항목 | 값 | 해석 |
|---|---:|---|
| Offline e-Check unique accept | 57.3% | 충돌 없는 TEE 수표의 정산 성공률 |
| Offline conflict auto resolve | 72.7% | 중복 serial 충돌을 무결성 점수로 자동 판정한 비율 |
| Offline conflict dispute | 27.3% | 자동 판정이 위험해 보류한 비율 |
| Blind treasure match | 17.0% | 무작위 근접 link에서 보물 match가 난 비율 |
| Blind treasure false reveal | 0.0% | commitment 구조상 false reveal은 0이어야 함 |
| Honest sensor physical ok | 91.0% | 정상 근접 probe가 즉시 물리 통과한 비율 |
| Relay sensor reject | 69.0% | 장거리 relay probe를 거절한 비율 |

## 2. 개발 판단

- Offline e-Check는 TEE 없이는 배포 불가다. 그러나 시뮬레이터는 `serial conflict + integrity score + dispute` 경로를 검증하기 시작했다.
- Blind Treasure는 commitment match만으로 끝내면 안 된다. 보상 인정에는 물리 score와 반복 조합 감쇠가 필요하다.
- 센서 모델은 아직 단순하지만 RSSI/latency/active challenge를 분리했으므로 Android 실측 로그로 보정할 수 있다.
- 즉시 범용 결제망은 이 세 검증이 안정화된 뒤에만 실험망으로 올라갈 수 있다.

## 3. 다음 구현 조건

```text
TEE rollback safety proven on target devices
sensor false-accept rate measured with real Android/iOS logs
blind treasure reward EV_attack < 0 under multi-device farming
settlement conflict/dispute flow tested under delayed submission
privacy public payload contains no raw device/location/social graph
```
