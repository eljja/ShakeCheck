# ShakeCheck Sensor Calibration Report

목적: 실제 또는 샘플 CSV 센서 로그를 세션 단위로 집계해 physical proof의 false accept/false reject를 계산한다.

## 1. 데이터 스키마

`session_id,label,distance_m,claimed_distance_m,rssi_dbm,latency_ms,active_challenge`

선택 필드: `environment_group`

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
| recommended instant threshold | 0.75 |
| false accept 95% CI at recommended threshold | 0.0% - 65.8% |
| false reject 95% CI at recommended threshold | 0.0% - 65.8% |
| worst environment group | indoor-obstructed |

## 3. 세션별 결과

| session | group | label | samples | score | verdict | inferred m | latency ms |
|---|---|---|---:|---:|---|---:|---:|
| honest-near-1 | indoor-open | honest | 6 | 0.966 | PHYSICAL_OK | 1.74 | 19.5 |
| honest-room-1 | indoor-open | honest | 6 | 0.877 | PHYSICAL_OK | 3.32 | 22.0 |
| relay-long-1 | outdoor-long | relay | 6 | 0.400 | PHYSICAL_REJECT | 28.04 | 165.0 |
| relay-soft-1 | indoor-obstructed | relay | 6 | 0.746 | PHYSICAL_PENDING | 8.71 | 63.0 |

## 4. Threshold sweep

| instant threshold | false accept | false reject | pending | weighted cost |
|---:|---:|---:|---:|---:|
| 0.60 | 50.0% | 0.0% | 0.0% | 4.000 |
| 0.65 | 50.0% | 0.0% | 0.0% | 4.000 |
| 0.70 | 50.0% | 0.0% | 0.0% | 4.000 |
| 0.75 | 0.0% | 0.0% | 25.0% | 0.087 |
| 0.78 | 0.0% | 0.0% | 25.0% | 0.087 |
| 0.80 | 0.0% | 0.0% | 25.0% | 0.087 |
| 0.85 | 0.0% | 0.0% | 25.0% | 0.087 |
| 0.90 | 0.0% | 0.0% | 50.0% | 0.175 |

## 5. Stratified risk

| group | sessions | honest | relay | false accept | relay nonreject | false reject | avg honest | avg relay |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| indoor-obstructed | 1 | 0 | 1 | 0.0% | 100.0% | 0.0% | 0.000 | 0.746 |
| indoor-open | 2 | 2 | 0 | 0.0% | 0.0% | 0.0% | 0.921 | 0.000 |
| outdoor-long | 1 | 0 | 1 | 0.0% | 0.0% | 0.0% | 0.000 | 0.400 |

환경별 그룹은 coarse test condition만 담아야 하며, 위치 이력이나 안정 기기 식별자를 포함하면 안 된다. 공개 승인 기준은 전체 평균이 아니라 최악 그룹이 목표 위험을 통과해야 한다.

## 6. Sample size guardrail

| 목표 주장 | 실패 0건일 때 필요한 공격/정상 세션 수 |
|---|---:|
| false accept < 5% with 95% confidence | 59 |
| false accept < 1% with 95% confidence | 299 |
| false accept < 0.1% with 95% confidence | 2995 |

실패가 0건이어도 표본이 작으면 안전을 주장할 수 없다. 위 표는 독립 표본이라는 단순 가정에서 필요한 최소 규모다.

## 7. 개발 판단

- false accept가 높으면 즉시 승인 threshold를 올리고 active challenge 또는 UWB/QR fallback을 요구해야 한다.
- false reject가 높으면 결제 실패가 아니라 pending/fallback UX로 흡수해야 한다.
- 권장 threshold는 false accept를 false reject보다 훨씬 비싸게 보는 비용 함수로 선택한다.
- confidence interval 상한이 목표 위험보다 낮아지기 전까지 공개 결제망의 즉시 승인을 주장하면 안 된다.
- 환경별 최악 그룹이 기준을 통과하지 못하면 전체 평균이 좋아도 public rollout을 막아야 한다.
- 이 리포트가 Android/iOS 실측 로그로 주기적으로 갱신되어야 공개 결제망 파라미터를 주장할 수 있다.
