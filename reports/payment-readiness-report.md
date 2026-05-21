# ShakeCheck 공개 결제망 Readiness 시뮬레이션

runs per case: `100`
seed: `20260523`

## 1. 케이스별 판정률

| case | status rates | avg limit | avg m_eff | avg physical | avg P_fake | avg EV_attack |
|---|---|---:|---:|---:|---:|---:|
| urban_small_retail | INSTANT_ACCEPTED:100% | 81.06 | 3.47 | 0.98 | 0.000059 | -43.80 |
| urban_meal_payment | INSTANT_ACCEPTED:100% | 91.41 | 3.93 | 0.99 | 0.000030 | -52.45 |
| rural_low_witness | PENDING_CAPTURE:100% | 25.28 | 0.89 | 0.99 | 0.129467 | -23.71 |
| high_value_person_to_person | REJECTED_OR_MANUAL_ESCROW:100% | 70.11 | 2.96 | 0.99 | 0.000584 | -83.93 |
| background_mobile_payment | PENDING_CAPTURE:100% | 17.92 | 0.79 | 0.68 | 0.176270 | -30.49 |
| relay_attack_attempt | REJECTED_OR_MANUAL_ESCROW:100% | 13.63 | 0.90 | 0.38 | 0.276156 | -33.02 |
| cluster_farm_payment | PENDING_CAPTURE:100% | 11.03 | 0.23 | 0.98 | 0.703306 | -87.85 |
| offline_echeck_small | ECHECK_PENDING_CLEARING:100% | 60.38 | 2.53 | 0.98 | 0.002314 | -38.33 |
| offline_echeck_high_value | REJECTED_OR_MANUAL_ESCROW:100% | 91.46 | 3.98 | 0.98 | 0.000108 | -71.95 |
| no_hardware_key | PENDING_CAPTURE:100% | 27.02 | 1.57 | 0.98 | 0.022868 | -37.76 |

## 2. 공개 가능성 판정

현재 모델 기준 공개 가능한 범위는 `제한된 파일럿`이다. 도심 소액 결제는 즉시 승인 후보가 될 수 있지만, 저밀도 지역, 고액 P2P, background-only, cluster farm, offline high-value는 pending/clearing/manual escrow가 필요하다.

공개 베타의 최소 조건:

- instant는 소액, hardware-backed key, active challenge, 충분한 physical score에서만 허용한다.
- offline e-Check는 TEE rollback 방어가 실기기에서 확인되기 전까지 금액 한도를 낮게 둔다.
- high-value는 PC Vault/co-sign/settlement finality 없이는 즉시 승인하지 않는다.
- 모든 공개 payload는 nullifier/commitment 중심이어야 하며 raw 위치, raw RF ID, 사회적 연결을 포함하지 않는다.
