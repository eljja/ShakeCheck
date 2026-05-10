# ShakeCheck Monte Carlo 리포트

runs per scenario: `200`
seed base: `1000`

| 시나리오 | 주요 판정률 | 평균 auth margin | 평균 m_eff | 평균 EV_attack |
|---|---|---:|---:|---:|
| 도심 편의점 소액 결제 | INSTANT_OK:100% | 3.81 | 5.32 | -67.65 |
| 지하철역 커피 결제 | INSTANT_OK:100% | 3.50 | 5.17 | -76.90 |
| 서울 골목 심야 P2P | INSTANT_OK:96%, PENDING_OR_GUARDED:4% | 0.89 | 3.32 | -80.17 |
| 농어촌 상점 결제 | PENDING_OR_GUARDED:100% | -2.82 | 0.01 | -18.70 |
| 미국 중부 개인 간 거래 | REJECT_OR_ESCROW:100% | -3.39 | 0.00 | -10.23 |
| 고액 중고차 거래 | PENDING_OR_GUARDED:98%, REJECT_OR_ESCROW:2% | -1.34 | 3.50 | -518.07 |
| 주택 계약금 | PENDING_OR_GUARDED:100% | -1.33 | 4.34 | -2717.34 |
| 모바일 도난 후 송금 | REJECT_OR_ESCROW:100% | 0.50 | 4.87 | -109.15 |
| 피싱 서명 유도 | REJECT_OR_ESCROW:100% | -4.79 | 0.00 | 279.05 |
| 보증자와 수신자 공모 | REJECT_OR_ESCROW:100% | -2.81 | 1.55 | -507.08 |
| 반복 clique 채굴 농장 | MINING_LIMITED:100% | -1.12 | 0.10 | -151.69 |
| 보물찾기 챌린지 1등 | MINING_LIMITED:1%, MINING_OK:99% | 3.83 | 4.73 | -50.61 |
| 대형 고정 인프라 내부 거래 | REJECT_OR_ESCROW:100% | -3.04 | 1.03 | -167.18 |
| 고정 PC node Sybil farming | SERVICE_LIMITED:100% | -2.40 | 0.00 | -73.27 |
| 저밀도 Witness Rescue 채굴 | MINING_LIMITED:100% | -1.96 | 0.01 | -20.70 |
| PC Vault 분실 복구 | RECOVERY_GUARDED:100% | -2.49 | 0.02 | -21.87 |

## 해석

- 판정률이 seed에 따라 크게 흔들리는 시나리오는 UI보다 parameter calibration이 먼저다.
- 평균 auth margin이 음수이면 즉시 승인 후보가 아니다.
- 평균 EV_attack이 양수이면 보류/거절이 아니라 protocol parameter를 다시 설계해야 한다.
