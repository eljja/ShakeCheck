# ShakeCheck 시뮬레이터 검증 보고서

seed: `42`

## 1. 판정 요약

| 시나리오 | 지역 | 판정 | auth/threshold | effective witness | physical | P_fake | EV_attack |
|---|---|---|---:|---:|---:|---:|---:|
| 도심 편의점 소액 결제 | 서울 고밀도 도심 | 즉시 승인 가능 | 7.25/2.38 | 5.43 | 0.94 | 0.000000 | -57.22 |
| 지하철역 커피 결제 | 초고밀도 상업지 | 즉시 승인 가능 | 6.88/2.51 | 5.21 | 0.83 | 0.000000 | -58.23 |
| 서울 골목 심야 P2P | 서울 고밀도 도심 | 즉시 승인 가능 | 5.18/3.31 | 3.41 | 0.89 | 0.000183 | -88.51 |
| 농어촌 상점 결제 | 농어촌 상점 | 거절 또는 별도 escrow | 0.47/2.88 | 0.00 | 0.42 | 0.766496 | -18.45 |
| 미국 중부 개인 간 거래 | 미국 중부 저밀도 | 거절 또는 별도 escrow | 0.23/3.42 | 0.00 | 0.20 | 0.794328 | -10.23 |
| 고액 중고차 거래 | 쇼핑몰/상점 anchor | 보류/보호 승인 | 6.11/5.74 | 4.43 | 0.79 | 0.000014 | -568.90 |
| 주택 계약금 | 서울 고밀도 도심 | 보류/보호 승인 | 6.20/6.55 | 4.50 | 0.82 | 0.000003 | -2704.85 |
| 모바일 도난 후 송금 | 서울 고밀도 도심 | 거절 또는 별도 escrow | 6.48/5.25 | 5.02 | 0.58 | 0.000073 | -121.06 |
| 피싱 서명 유도 | 세계 평균 | 거절 또는 별도 escrow | 0.49/4.99 | 0.00 | 0.29 | 0.808943 | 280.37 |
| 보증자와 수신자 공모 | 서울 고밀도 도심 | 거절 또는 별도 escrow | 3.31/5.25 | 1.62 | 0.82 | 0.032305 | -511.40 |
| 반복 clique 채굴 농장 | 서울 고밀도 도심 | 채굴 가능 | 1.74/2.10 | 0.10 | 0.76 | 0.851340 | -151.16 |
| 보물찾기 챌린지 1등 | 쇼핑몰/상점 anchor | 채굴 가능 | 5.53/1.80 | 3.78 | 0.85 | 0.000002 | -41.21 |
| 대형 고정 인프라 내부 거래 | 쇼핑몰/상점 anchor | 거절 또는 별도 escrow | 3.02/4.96 | 1.26 | 0.87 | 0.055569 | -268.66 |
| 고정 PC node Sybil farming | 세계 평균 | 서비스 node 제한 | 0.64/2.60 | 0.00 | 0.44 | 0.842417 | -73.17 |
| 저밀도 Witness Rescue 채굴 | 미국 중부 저밀도 | 제한 채굴 | 0.63/2.00 | 0.00 | 0.60 | 0.766496 | -20.65 |
| PC Vault 분실 복구 | 세계 평균 | 보호 복구 | 0.61/2.70 | 0.00 | 0.42 | 0.754771 | -21.76 |

## 2. 시나리오별 그래프

### 도심 편의점 소액 결제

- 지역: 서울 고밀도 도심
- 판정: `즉시 승인 가능`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `7`
- 신규성/공모 감쇠: `0.906`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `92` obs, `9` vendor buckets, RSSI spread `54`
- physical assurance: relay `0.79`, cluster `0.92`, platform `0.81`, score `0.94`
- 한도: `69.68 V`

```text
Auth      [####################] 7.25
Threshold [####################] 2.38
Witness   [##################..] 5.43
Context   [##################..] 0.88
Physical  [###################.] 0.94
```

### 지하철역 커피 결제

- 지역: 초고밀도 상업지
- 판정: `즉시 승인 가능`
- ambient 예상 장비: `178.46`
- signed witness 기대값/샘플: `10.77` / `7`
- 신규성/공모 감쇠: `0.868`
- synthetic platform: `ios_foreground`
- synthetic RF 관측: `116` obs, `10` vendor buckets, RSSI spread `52`
- physical assurance: relay `0.80`, cluster `0.91`, platform `0.78`, score `0.83`
- 한도: `63.19 V`

```text
Auth      [####################] 6.88
Threshold [####################] 2.51
Witness   [#################...] 5.21
Context   [#################...] 0.84
Physical  [#################...] 0.83
```

### 서울 골목 심야 P2P

- 지역: 서울 고밀도 도심
- 판정: `즉시 승인 가능`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `11`
- 신규성/공모 감쇠: `0.568`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `100` obs, `9` vendor buckets, RSSI spread `56`
- physical assurance: relay `0.81`, cluster `0.78`, platform `0.78`, score `0.89`
- 한도: `47.09 V`

```text
Auth      [####################] 5.18
Threshold [####################] 3.31
Witness   [###########.........] 3.41
Context   [##################..] 0.88
Physical  [##################..] 0.89
```

### 농어촌 상점 결제

- 지역: 농어촌 상점
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `0.27`
- signed witness 기대값/샘플: `0.01` / `0`
- 신규성/공모 감쇠: `0.712`
- synthetic platform: `android_background`
- synthetic RF 관측: `1` obs, `1` vendor buckets, RSSI spread `12`
- physical assurance: relay `0.21`, cluster `0.21`, platform `0.41`, score `0.42`
- 한도: `3.63 V`

```text
Auth      [###.................] 0.47
Threshold [####################] 2.88
Witness   [....................] 0.00
Context   [#...................] 0.05
Physical  [########............] 0.42
```

- 현재 증거만으로 승인 불가
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 physical assurance 부족: instant 대신 pending/fallback 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- 가상 platform reliability 낮음: background 가정 금지

### 미국 중부 개인 간 거래

- 지역: 미국 중부 저밀도
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `0.13`
- signed witness 기대값/샘플: `0.00` / `0`
- 신규성/공모 감쇠: `0.644`
- synthetic platform: `ios_background`
- synthetic RF 관측: `0` obs, `0` vendor buckets, RSSI spread `11`
- physical assurance: relay `0.00`, cluster `0.11`, platform `0.25`, score `0.20`
- 한도: `3.22 V`

```text
Auth      [#...................] 0.23
Threshold [####################] 3.42
Witness   [....................] 0.00
Context   [#...................] 0.03
Physical  [####................] 0.20
```

- 현재 증거만으로 승인 불가
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 physical assurance 부족: instant 대신 pending/fallback 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- 가상 platform reliability 낮음: background 가정 금지

### 고액 중고차 거래

- 지역: 쇼핑몰/상점 anchor
- 판정: `보류/보호 승인`
- ambient 예상 장비: `87.94`
- signed witness 기대값/샘플: `5.70` / `8`
- 신규성/공모 감쇠: `0.738`
- synthetic platform: `qr_nfc_fallback`
- synthetic RF 관측: `40` obs, `6` vendor buckets, RSSI spread `64`
- physical assurance: relay `0.84`, cluster `0.69`, platform `0.81`, score `0.79`
- 한도: `3755.52 V`

```text
Auth      [####################] 6.11
Threshold [####################] 5.74
Witness   [###############.....] 4.43
Context   [##################..] 0.90
Physical  [################....] 0.79
```

- 즉시 final 금지, hold/capture/settlement 필요
- PC Vault 또는 recovery delay 적용
- 보증 한도 3528.00 반영

### 주택 계약금

- 지역: 서울 고밀도 도심
- 판정: `보류/보호 승인`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `6`
- 신규성/공모 감쇠: `0.750`
- synthetic platform: `qr_nfc_fallback`
- synthetic RF 관측: `62` obs, `10` vendor buckets, RSSI spread `57`
- physical assurance: relay `0.89`, cluster `0.77`, platform `0.80`, score `0.82`
- 한도: `21327.80 V`

```text
Auth      [###################.] 6.20
Threshold [####################] 6.55
Witness   [###############.....] 4.50
Context   [##################..] 0.88
Physical  [################....] 0.82
```

- 즉시 final 금지, hold/capture/settlement 필요
- PC Vault 또는 recovery delay 적용
- 보증 한도 22050.00 반영

### 모바일 도난 후 송금

- 지역: 서울 고밀도 도심
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `11`
- 신규성/공모 감쇠: `0.837`
- synthetic platform: `android_background`
- synthetic RF 관측: `35` obs, `6` vendor buckets, RSSI spread `45`
- physical assurance: relay `0.40`, cluster `0.77`, platform `0.44`, score `0.58`
- 한도: `58.09 V`

```text
Auth      [####################] 6.48
Threshold [####################] 5.25
Witness   [#################...] 5.02
Context   [##################..] 0.88
Physical  [############........] 0.58
```

- 현재 증거만으로 승인 불가
- 가상 physical assurance 부족: instant 대신 pending/fallback 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 platform reliability 낮음: background 가정 금지

### 피싱 서명 유도

- 지역: 세계 평균
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `0.19`
- signed witness 기대값/샘플: `0.01` / `0`
- 신규성/공모 감쇠: `0.850`
- synthetic platform: `ios_background`
- synthetic RF 관측: `0` obs, `0` vendor buckets, RSSI spread `16`
- physical assurance: relay `0.24`, cluster `0.21`, platform `0.26`, score `0.29`
- 한도: `4.39 V`

```text
Auth      [##..................] 0.49
Threshold [####################] 4.99
Witness   [....................] 0.00
Context   [####................] 0.20
Physical  [######..............] 0.29
```

- 현재 증거만으로 승인 불가
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 physical assurance 부족: instant 대신 pending/fallback 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- 가상 platform reliability 낮음: background 가정 금지

### 보증자와 수신자 공모

- 지역: 서울 고밀도 도심
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `6`
- 신규성/공모 감쇠: `0.270`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `95` obs, `11` vendor buckets, RSSI spread `49`
- physical assurance: relay `0.76`, cluster `0.58`, platform `0.78`, score `0.82`
- 한도: `166.19 V`

```text
Auth      [#############.......] 3.31
Threshold [####################] 5.25
Witness   [#####...............] 1.62
Context   [##################..] 0.88
Physical  [################....] 0.82
```

- 현재 증거만으로 승인 불가
- 공모 위험 높음: clique 감쇠/slashing 필요
- 보증 한도 147.00 반영

### 반복 clique 채굴 농장

- 지역: 서울 고밀도 도심
- 판정: `채굴 가능`
- ambient 예상 장비: `121.18`
- signed witness 기대값/샘플: `9.09` / `9`
- 신규성/공모 감쇠: `0.016`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `87` obs, `9` vendor buckets, RSSI spread `63`
- physical assurance: relay `0.74`, cluster `0.37`, platform `0.84`, score `0.76`
- 한도: `11.26 V`

```text
Auth      [#################...] 1.74
Threshold [####################] 2.10
Witness   [....................] 0.10
Context   [##################..] 0.88
Physical  [###############.....] 0.76
```

- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- 공모 위험 높음: clique 감쇠/slashing 필요

### 보물찾기 챌린지 1등

- 지역: 쇼핑몰/상점 anchor
- 판정: `채굴 가능`
- ambient 예상 장비: `87.94`
- signed witness 기대값/샘플: `5.70` / `4`
- 신규성/공모 감쇠: `0.944`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `81` obs, `10` vendor buckets, RSSI spread `67`
- physical assurance: relay `0.90`, cluster `0.89`, platform `0.77`, score `0.85`
- 한도: `51.13 V`

```text
Auth      [####################] 5.53
Threshold [####################] 1.80
Witness   [#############.......] 3.78
Context   [##################..] 0.90
Physical  [#################...] 0.85
```

### 대형 고정 인프라 내부 거래

- 지역: 쇼핑몰/상점 anchor
- 판정: `거절 또는 별도 escrow`
- ambient 예상 장비: `87.94`
- signed witness 기대값/샘플: `5.70` / `7`
- 신규성/공모 감쇠: `0.209`
- synthetic platform: `stationary_node`
- synthetic RF 관측: `81` obs, `9` vendor buckets, RSSI spread `67`
- physical assurance: relay `0.85`, cluster `0.61`, platform `0.84`, score `0.87`
- 한도: `24.26 V`

```text
Auth      [############........] 3.02
Threshold [####################] 4.96
Witness   [####................] 1.26
Context   [##################..] 0.90
Physical  [#################...] 0.87
```

- 현재 증거만으로 승인 불가
- 공모 위험 높음: clique 감쇠/slashing 필요

### 고정 PC node Sybil farming

- 지역: 세계 평균
- 판정: `서비스 node 제한`
- ambient 예상 장비: `0.19`
- signed witness 기대값/샘플: `0.01` / `0`
- 신규성/공모 감쇠: `0.086`
- synthetic platform: `stationary_node`
- synthetic RF 관측: `0` obs, `0` vendor buckets, RSSI spread `21`
- physical assurance: relay `0.43`, cluster `0.00`, platform `0.85`, score `0.44`
- 한도: `4.64 V`

```text
Auth      [#####...............] 0.64
Threshold [####################] 2.60
Witness   [....................] 0.00
Context   [####................] 0.20
Physical  [#########...........] 0.44
```

- owner/cell cap 없이는 고정 node farming 위험
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- 공모 위험 높음: clique 감쇠/slashing 필요

### 저밀도 Witness Rescue 채굴

- 지역: 미국 중부 저밀도
- 판정: `제한 채굴`
- ambient 예상 장비: `0.13`
- signed witness 기대값/샘플: `0.00` / `0`
- 신규성/공모 감쇠: `0.930`
- synthetic platform: `android_foreground`
- synthetic RF 관측: `0` obs, `0` vendor buckets, RSSI spread `24`
- physical assurance: relay `0.41`, cluster `0.32`, platform `0.73`, score `0.60`
- 한도: `3.73 V`

```text
Auth      [######..............] 0.63
Threshold [####################] 2.00
Witness   [....................] 0.00
Context   [#...................] 0.03
Physical  [############........] 0.60
```

- 채굴 보상은 cap 또는 rescue mode 필요
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요

### PC Vault 분실 복구

- 지역: 세계 평균
- 판정: `보호 복구`
- ambient 예상 장비: `0.19`
- signed witness 기대값/샘플: `0.01` / `0`
- 신규성/공모 감쇠: `0.885`
- synthetic platform: `qr_nfc_fallback`
- synthetic RF 관측: `0` obs, `0` vendor buckets, RSSI spread `18`
- physical assurance: relay `0.23`, cluster `0.20`, platform `0.71`, score `0.42`
- 한도: `36.78 V`

```text
Auth      [#####...............] 0.61
Threshold [####################] 2.70
Witness   [....................] 0.00
Context   [####................] 0.20
Physical  [########............] 0.42
```

- 복구 지연, recovery quorum, 기존 device 확인 필요
- k-anonymity 부족: coarse bucket 또는 proof 비공개 필요
- 가상 릴레이 저항도 낮음: active challenge 또는 QR/NFC 보강 필요
- 가상 person cluster 신뢰도 낮음: 다중 기기 Sybil 감쇠 필요
- PC Vault 또는 recovery delay 적용

## 3. 시스템 장기 유지 경제 예시

가정: 평균 결제액 15 V, 사용자당 일 1.5회 거래, 수수료 0.3% + 0.01 V.

| 사용자 | 연간 거래 수 | 연간 거래액 | 수수료 pool | 이동 채굴 | 고정 node | burn |
|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 5,475,000 | 82,125,000 V | 301,125 V | 120,450 V | 60,225 V | 75,281 V |
| 100,000 | 54,750,000 | 821,250,000 V | 3,011,250 V | 1,204,500 V | 602,250 V | 752,812 V |
| 1,000,000 | 547,500,000 | 8,212,500,000 V | 30,112,500 V | 12,045,000 V | 6,022,500 V | 7,528,125 V |
| 10,000,000 | 5,475,000,000 | 82,125,000,000 V | 301,125,000 V | 120,450,000 V | 60,225,000 V | 75,281,250 V |
| 100,000,000 | 54,750,000,000 | 821,250,000,000 V | 3,011,250,000 V | 1,204,500,000 V | 602,250,000 V | 752,812,500 V |

## 4. 보물찾기 보상 곡선

budget 100 V, rank penalty와 time decay를 동시에 적용한 예시.

| rank | reward | graph |
|---:|---:|---|
| 1 | 100.00 V | `####################` |
| 2 | 65.75 V | `#############.......` |
| 3 | 43.23 V | `#########...........` |
| 4 | 28.42 V | `######..............` |
| 5 | 18.69 V | `####................` |
| 6 | 12.29 V | `##..................` |
| 7 | 8.08 V | `##..................` |
| 8 | 5.31 V | `#...................` |
| 9 | 3.49 V | `#...................` |
| 10 | 2.30 V | `....................` |
| 11 | 1.51 V | `....................` |
| 12 | 0.99 V | `....................` |

## 5. 결론

- 즉시 승인: `3`개
- 보류/보호 승인: `2`개
- 채굴 계열: `3`개
- 복구 계열: `1`개
- 고정 node 계열: `1`개
- 거절/별도 escrow: `6`개

시뮬레이션상 ShakeCheck는 단일 모드 결제망이 아니라 adaptive check layer로 구현해야 한다. 도심 소액은 즉시성이 가능하지만, 저밀도·고액·공모 위험 거래는 pending, PC Vault, 보증 bond, settlement finality가 필요하다.
