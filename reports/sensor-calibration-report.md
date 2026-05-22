# ShakeCheck Sensor Calibration Report

목적: 실제 또는 샘플 CSV 센서 로그를 세션 단위로 집계해 physical proof의 false accept/false reject를 계산한다.

## 1. 데이터 스키마

`session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge`

이 스키마에는 raw device id, raw MAC, 위치 이력, 사회적 연결이 포함되지 않는다.

## 2. 요약

| metric | value |
|---|---:|
| sessions | 4 |
| honest sessions | 2 |
| relay sessions | 2 |
| false accept rate | 0.0% |
| relay nonreject rate | 50.0% |
| false reject rate | 0.0% |
| pending rate | 25.0% |
| avg honest score | 0.921 |
| avg relay score | 0.573 |

## 3. 세션별 결과

| session | label | samples | score | verdict | inferred m | latency ms |
|---|---|---:|---:|---|---:|---:|
| honest-near-1 | honest | 6 | 0.966 | PHYSICAL_OK | 1.74 | 19.5 |
| honest-room-1 | honest | 6 | 0.877 | PHYSICAL_OK | 3.32 | 22.0 |
| relay-long-1 | relay | 6 | 0.400 | PHYSICAL_REJECT | 28.04 | 165.0 |
| relay-soft-1 | relay | 6 | 0.746 | PHYSICAL_PENDING | 8.71 | 63.0 |

## 4. 개발 판단

- false accept가 높으면 즉시 승인 threshold를 올리고 active challenge 또는 UWB/QR fallback을 요구해야 한다.
- false reject가 높으면 결제 실패가 아니라 pending/fallback UX로 흡수해야 한다.
- 이 리포트가 Android/iOS 실측 로그로 주기적으로 갱신되어야 공개 결제망 파라미터를 주장할 수 있다.
