# ShakeCheck Monte Carlo 리포트

runs per scenario: `20`
seed base: `1000`

| 시나리오 | 주요 판정률 | 평균 auth margin | 평균 m_eff | 평균 physical | 평균 EV_attack |
|---|---|---:|---:|---:|---:|
| 도심 편의점 소액 결제 | INSTANT_OK:100% | 4.69 | 5.30 | 0.89 | -71.22 |
| 지하철역 커피 결제 | INSTANT_OK:100% | 4.34 | 5.17 | 0.84 | -80.48 |
| 서울 골목 심야 P2P | INSTANT_OK:100% | 1.78 | 3.35 | 0.86 | -75.00 |
| 농어촌 상점 결제 | PENDING_OR_GUARDED:5%, REJECT_OR_ESCROW:95% | -2.52 | 0.04 | 0.28 | -19.07 |
| 미국 중부 개인 간 거래 | REJECT_OR_ESCROW:100% | -3.17 | 0.00 | 0.22 | -10.23 |
| 고액 중고차 거래 | PENDING_OR_GUARDED:100% | -0.45 | 3.58 | 0.81 | -526.85 |
| 주택 계약금 | PENDING_OR_GUARDED:100% | -0.36 | 4.46 | 0.85 | -2721.54 |
| 모바일 도난 후 송금 | REJECT_OR_ESCROW:100% | 1.28 | 5.02 | 0.63 | -114.06 |
| 피싱 서명 유도 | REJECT_OR_ESCROW:100% | -4.57 | 0.00 | 0.23 | 280.37 |
| 보증자와 수신자 공모 | REJECT_OR_ESCROW:100% | -2.00 | 1.58 | 0.78 | -512.74 |
| 반복 clique 채굴 농장 | MINING_OK:100% | -0.46 | 0.09 | 0.67 | -148.41 |
| 보물찾기 챌린지 1등 | MINING_OK:100% | 4.48 | 4.49 | 0.89 | -48.46 |
| 대형 고정 인프라 내부 거래 | REJECT_OR_ESCROW:100% | -2.22 | 1.01 | 0.83 | -141.04 |
| 고정 PC node Sybil farming | SERVICE_LIMITED:100% | -1.91 | 0.00 | 0.49 | -73.17 |
| 저밀도 Witness Rescue 채굴 | MINING_LIMITED:100% | -1.43 | 0.00 | 0.54 | -20.65 |
| PC Vault 분실 복구 | RECOVERY_GUARDED:100% | -1.90 | 0.09 | 0.51 | -22.33 |

## 해석

- 판정률이 seed에 따라 크게 흔들리는 시나리오는 UI보다 parameter calibration이 먼저다.
- 평균 auth margin이 음수이면 즉시 승인 후보가 아니다.
- 평균 physical이 낮으면 실측 없이도 background/fallback UX를 먼저 검증해야 한다.
- 평균 EV_attack이 양수이면 보류/거절이 아니라 protocol parameter를 다시 설계해야 한다.
