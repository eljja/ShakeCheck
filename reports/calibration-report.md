# ShakeCheck Calibration 리포트

## 1. 가짜 quorum 민감도

| p_bad | m_eff | P_fake |
|---:|---:|---:|
| 0.03 | 1 | 0.03000000 |
| 0.03 | 2 | 0.00090000 |
| 0.03 | 3 | 0.00002700 |
| 0.03 | 4 | 0.00000081 |
| 0.03 | 5 | 0.00000002 |
| 0.03 | 6 | 0.00000000 |
| 0.05 | 1 | 0.05000000 |
| 0.05 | 2 | 0.00250000 |
| 0.05 | 3 | 0.00012500 |
| 0.05 | 4 | 0.00000625 |
| 0.05 | 5 | 0.00000031 |
| 0.05 | 6 | 0.00000002 |
| 0.10 | 1 | 0.10000000 |
| 0.10 | 2 | 0.01000000 |
| 0.10 | 3 | 0.00100000 |
| 0.10 | 4 | 0.00010000 |
| 0.10 | 5 | 0.00001000 |
| 0.10 | 6 | 0.00000100 |
| 0.20 | 1 | 0.20000000 |
| 0.20 | 2 | 0.04000000 |
| 0.20 | 3 | 0.00800000 |
| 0.20 | 4 | 0.00160000 |
| 0.20 | 5 | 0.00032000 |
| 0.20 | 6 | 0.00006400 |
| 0.35 | 1 | 0.35000000 |
| 0.35 | 2 | 0.12250000 |
| 0.35 | 3 | 0.04287500 |
| 0.35 | 4 | 0.01500625 |
| 0.35 | 5 | 0.00525219 |
| 0.35 | 6 | 0.00183827 |

## 2. 최소 유효 witness 수

Target: `P_fake <= 0.0001`

| p_bad | minimum m_eff |
|---:|---:|
| 0.03 | 3 |
| 0.05 | 4 |
| 0.10 | 4 |
| 0.20 | 6 |
| 0.35 | 9 |

## 3. 지역별 witness 가능성

| 지역 | signed witness 기대값 | 권장 모드 |
|---|---:|---|
| 세계 평균 | 0.01 | pending_or_anchor_required |
| 서울 고밀도 도심 | 9.09 | instant_candidate |
| 초고밀도 상업지 | 10.77 | instant_candidate |
| 농어촌 상점 | 0.01 | pending_or_anchor_required |
| 미국 중부 저밀도 | 0.00 | pending_or_anchor_required |
| 쇼핑몰/상점 anchor | 5.70 | instant_candidate |

## 4. Synthetic platform prior

실측 로그가 아니라 공식 OS 제약과 제품 가정을 반영한 가상 prior다.

| profile | scan reliability | active challenge | hardware key | 권장 사용 |
|---|---:|---:|---:|---|
| android_foreground | 0.78 | 0.82 | 0.74 | instant_candidate |
| android_background | 0.48 | 0.36 | 0.74 | pending_or_fallback |
| ios_foreground | 0.70 | 0.74 | 0.82 | instant_candidate |
| ios_background | 0.30 | 0.24 | 0.82 | background_only_not_instant |
| qr_nfc_fallback | 0.74 | 0.92 | 0.70 | instant_candidate |
| stationary_node | 0.88 | 0.86 | 0.90 | instant_candidate |

## 5. 해석

- `m_eff=3`은 지역의 bad/colluding 확률이 매우 낮을 때만 충분하다.
- 고밀도 지역은 즉시 check를 시도할 수 있지만, 저밀도 지역은 pending, anchor, vault-assisted flow가 필요하다.
- 이 시뮬레이터의 목표는 실측 보정이 아니라 synthetic prior로 실제 구동 경로를 끝까지 검증하는 것이다.
