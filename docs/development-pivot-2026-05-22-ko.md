# ShakeCheck 개발 방향 피벗 계획

작성일: 2026-05-22

## 1. 현재 변경 검토 결과

최근 변경은 `Local Proof SDK + Simulator`를 중심으로 빠르게 확장되었다. 현재 저장소는 다음 상태에 도달했다.

| 영역 | 현재 상태 | 판단 |
|---|---|---|
| SDK | `PhysicalAssurance`, privacy-safe context, receipt/decision 모델 존재 | 결제/인증 공통 코어로 유지 가능 |
| Simulator | 지역/공모/경제/장기 실행/HTML 시각화/합성 관측 profile 존재 | 배포 전 안전 구간 계산의 중심 도구로 계속 확장 |
| Android | BLE 스캐너와 context adapter scaffold 존재 | 실제 RF 로그 수집의 첫 플랫폼으로 적합 |
| PC Vault | co-sign, pairing, registry prototype 존재 | 고액 보호/복구 장치로 유지하되 필수 보증 은행처럼 키우면 안 됨 |
| 문서 | e-Check, blind treasure, treasure encounter, 전략 비판 문서 추가 | 방향성은 좋지만 코드 검증이 뒤따라야 함 |

핵심 결론은 명확하다. ShakeCheck를 바로 범용 결제망으로 배포하면 안 된다. 먼저 `물리 조우 증명`, `TEE offline e-Check`, `blind treasure 채굴`, `정산 충돌 판정`이 시뮬레이터에서 경제적으로 깨지지 않는지 확인해야 한다.

## 2. 개발 방향의 수정

### 2.1. 온라인 결제만으로는 e-Check가 아니다

기존 구조는 송신자와 수신자가 모두 온라인인 결제를 기준으로 했다. 이 구조는 카드 승인/보류 결제에는 가깝지만, 진짜 수표처럼 “발행, 보관, 양도, 후행 청구”가 가능한 e-Check와는 다르다.

따라서 다음 2개 레이어를 분리한다.

| 레이어 | 목적 | 즉시성 |
|---|---|---|
| Online Shake Payment | 양측 온라인 상태의 빠른 승인/보류 | 빠름 |
| Offline e-Check | TEE가 잔액을 차감하고 서명한 지연 청구 수표 | 발행은 빠르지만 최종 정산은 지연 |

Offline e-Check의 성립 조건은 다음이다.

```text
TEE offline balance >= check amount
TEE monotonic serial is strictly increasing
e-Check contains issuer signature + receiver + amount + serial
e-Check contains physical encounter evidence
settlement layer rejects duplicate issuer serials
```

동일 `issuer_id, serial`의 e-Check가 2개 이상 도착하면 이중지불 충돌이다. 자동 정산은 더 높은 무결성 점수를 가진 e-Check만 승인하고, 점수 차이가 작으면 보류한다.

```text
I_check = 0.26 W + 0.22 E_rf + 0.24 D_st + 0.18 H + 0.10 F
W = 1 - exp(-0.55 * independent_witnesses)
```

| 기호 | 의미 |
|---|---|
| `W` | 독립 witness 수의 포화 점수 |
| `E_rf` | RF entropy와 채널 다양성 |
| `D_st` | 공간-시간 증거의 조밀도 |
| `H` | hardware-backed key/TEE 신뢰도 |
| `F` | freshness, 즉 최근성과 replay 저항 |

### 2.2. 보증인은 자본 권력이 아니라 위험 가격 산정자로 제한

보증자가 자본을 걸고 모든 거래를 크게 키우는 구조는 결국 자본 집중형 신용 기관으로 퇴행할 수 있다. 따라서 보증 기능은 다음 원칙으로 제한한다.

| 원칙 | 내용 |
|---|---|
| 선택 참여 | 보증인은 자발적으로만 위험을 인수한다. 자동 참여 금지 |
| 한도 상한 | 보증 한도는 자본뿐 아니라 독립성, 지역 분산, 과거 손실률로 제한 |
| 시장 분산 | 하나의 거대 보증자보다 여러 작은 보증자의 부분 인수를 선호 |
| 물리 증거 우선 | 낮은 `I_check`를 자본만으로 덮지 못하게 한다 |

보증의 목표는 “사기를 막는 중앙 신용기관”이 아니라 “수취인이 지연 정산 e-Check를 빠르게 유동화할 때 붙는 위험 프리미엄 시장”이다.

### 2.3. Proof-of-Encounter는 의미와 재미를 동시에 가져야 한다

채굴은 계산량이 아니라 실제 조우의 희소성에서 나와야 한다. 그러나 단순 백그라운드 스캔은 재미가 없고, 다중 기기 농장에 취약하다. 따라서 기본 채굴 UX는 `Blind Treasure Encounter`로 둔다.

보물은 장소가 아니다. 네트워크가 에포크마다 비밀 보물 peer를 선택하고, 공개값은 커밋먼트만 남긴다.

```text
C_t = Hash(Pseudonym(device, epoch) || epoch_salt)
```

사용자는 상대의 실제 ID를 모른 채 로컬 link를 만들고, link 순간에만 `Hash(peer_pseudonym || epoch_salt) == C_t`를 확인한다. 이 구조는 GPS 좌표 보물보다 안전하다.

| 위험 | 방어 |
|---|---|
| GPS spoofing | 보물이 좌표가 아니라 peer commitment이므로 직접 수익성 감소 |
| 스토킹 | 보물 peer는 조우 전 식별 불가 |
| 다중 기기 농장 | 반복 조합 감쇠, RF 다양성, active challenge로 보상 제한 |
| 릴레이 공격 | 짧은 세션 challenge, RSSI/시간 일관성, hardware key 요구 |

## 3. 시뮬레이터 개발 로드맵

### Phase A: Offline e-Check / TEE conflict simulator

완료 기준:

- TEE 유사 wallet이 offline balance와 monotonic serial을 가진다.
- e-Check 발행 시 balance가 감소한다.
- 동일 serial의 중복 e-Check가 들어오면 정산 계층이 충돌을 감지한다.
- 높은 `I_check`는 자동 승인되고, 낮은 쪽은 거절된다.
- 점수 차이가 작으면 자동 승인하지 않고 dispute로 보류한다.

현재 구현:

- `shakecheck_sim/offline_echeck.py`
- `python -m shakecheck_sim.cli offline-echeck --out reports/offline-echeck-report.md`

### Phase B: Blind Treasure / Proof-of-Encounter simulator

완료 기준:

- 에포크별 hidden treasure peer를 선택한다.
- 공개 commitment만으로는 peer를 역추적할 수 없어야 한다.
- 실제 peer pseudonym과 link된 순간에만 match가 난다.
- 선착순/시간 경과 보상은 지수 감쇠한다.
- physical score가 낮은 match는 보상하지 않는다.

현재 구현:

- `shakecheck_sim/blind_treasure.py`
- `python -m shakecheck_sim.cli blind-treasure --out reports/blind-treasure-report.md`

### Phase C: Sensor realism simulator

다음 우선순위다. 현재 `synthetic.py`는 플랫폼별 사전확률 모델이다. 배포 가능성 평가에는 더 낮은 레벨의 물리 센서 모델이 필요하다.

필요 기능:

- BLE RSSI 거리 감쇠: `RSSI(d) = P_tx - 10 n log10(d) + noise`
- 여러 스캔 window에서 RSSI variance 계산
- relay 후보 탐지: active challenge 지연, RSSI 급변, vendor bucket 불일치
- Wi-Fi/BLE/UWB/QR/NFC fallback별 신뢰도 비교
- Android 실제 로그와 합성 모델의 오차 보정

### Phase D: Android real log loop

Android 앱은 결제 앱이 아니라 측정 앱으로 먼저 사용한다.

수집해야 할 값:

- raw identifier가 아닌 회전 pseudonym과 bucketized observation
- foreground/background scan 성공률
- RSSI 분산
- active challenge 성공률과 지연 시간
- hardware-backed key 가능 여부
- 사용자가 동의한 테스트 세션의 실패율

금지:

- 원본 위치 이력 업로드
- 안정 MAC/BLE ID 업로드
- 사회적 그래프 업로드

### Phase E: Hardware TEE feasibility

Offline e-Check는 실제 TEE 없이는 배포하면 안 된다.

확인 대상:

- Android StrongBox/Keystore rollback 방어
- Apple Secure Enclave/Keychain/App Attest 조합
- Windows TPM 기반 PC Vault
- monotonic counter 또는 서버 동기화 없는 rollback 탐지 가능성
- 기기 분실/교체/복구 시 bond와 offline balance 처리

## 4. 배포 전 가능성 평가 기준

배포 후보가 되려면 다음 조건을 모두 통과해야 한다.

```text
EV_attack = P_success * Gain - Cost_move - Cost_devices - Expected_slashing - Fees < 0
P_fake = p_bad ^ m_eff
m_eff = signed_witnesses * novelty * diversity * physical_assurance
```

| 항목 | 통과 기준 |
|---|---|
| 온라인 소액 결제 | 대부분 instant 또는 pending으로 정상 UX 가능 |
| 저밀도 지역 | 즉시 승인 대신 pending/anchor/TEE e-Check로 기능 유지 |
| offline e-Check | 동일 serial 충돌 탐지와 dispute 흐름 존재 |
| blind treasure | GPS spoofing보다 실제 encounter가 유리 |
| 보증 시장 | 자본 집중 없이 risk premium이 분산됨 |
| privacy | raw device/location/social graph가 공개 payload에 없음 |

## 5. 지금의 우선순위

1. `offline-echeck`와 `blind-treasure` 시뮬레이터를 기존 Monte Carlo/long-run에 연결한다.
2. BLE RSSI/relay sensor realism 모듈을 추가한다.
3. Android BLE 로그를 synthetic model 보정값으로 가져오는 importer를 만든다.
4. offline e-Check의 dispute/fraud/slashing을 여러 지역과 사용량 시나리오로 반복 계산한다.
5. TEE가 없는 환경에서는 offline e-Check를 비활성화하고 online pending만 허용한다.

현재 개발 판단:

```text
ShakeCheck는 "즉시 범용 결제 코인"으로 배포할 단계가 아니다.
하지만 "TEE e-Check + Proof-of-Encounter + Blind Treasure + privacy-safe local proof" 조합은
검증 가능한 연구/프로토타입 가치가 있다.
다음 개발은 결제 UX가 아니라 시뮬레이터의 공격 재현성과 실제 센서 로그 보정에 집중한다.
```
