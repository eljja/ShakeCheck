# ShakeCheck 전략 비판 반영안

작성일: 2026-05-19

이 문서는 현재 비판을 개발 결정으로 전환한 것이다. 결론은 명확하다. 지금 단계에서 ShakeCheck를 범용 L1 합의 알고리즘으로 밀어붙이면 물리 계층 공격, 모바일 OS 제약, 초기 밀도 부족 때문에 검증 가능한 제품으로 수렴하기 어렵다. 당분간 목표를 `Proof-of-Encounter SDK + 제한된 현장 데모`로 좁힌다.

## 1. 즉시 반영한 개발 원칙

### 물리 신뢰도 없는 즉시 승인은 금지

기존 SDK는 `k-anonymity`, RF entropy, witness 수가 충분하면 즉시 승인으로 갈 수 있었다. 이제 `LocalContextSummary`는 선택적으로 `PhysicalAssurance`를 포함하며, 기본 평가 경로는 다음 값을 요구한다.

| 항목 | 의미 | 실패 시 처리 |
|---|---|---|
| `relay_resistance` | 릴레이/장거리 수집 공격에 대한 저항도 | 즉시 승인 금지 |
| `cluster_confidence` | witness가 같은 사람의 다중 기기가 아닐 가능성 | 즉시 승인 금지 |
| `platform_reliability` | OS 권한, foreground/background, scan window 신뢰도 | 즉시 승인 금지 |
| `hardware_backed_key` | Keystore/Secure Enclave 등 키 보호 여부 | 점수 보강 |
| `active_challenge` | 단순 수동 관측이 아닌 세션성 challenge 여부 | 점수 보강 |

이 값이 없으면 SDK는 `physical assurance missing` 사유로 reject/pending 경로를 타야 한다.

### Person Cluster는 식별자가 아니라 불확실성 모델이다

`person_cluster_hint`는 제품 신원 식별자가 아니다. 실제 구현에서는 원본 MAC, GPS, 관성 센서 trace를 업로드하지 않고, 로컬에서 계산된 `cluster_confidence`만 proof 평가에 반영한다. 연구 과제는 “한 사람의 다중 기기”와 “가까이 있는 여러 사람”을 구별하는 센서 융합 모델의 정확도와 오탐/미탐 비용을 측정하는 것이다.

### BLE는 단독 근접성 증명이 아니다

BLE observation count나 RSSI spread만으로 결제를 확정하지 않는다. Android 스파이크는 BLE 결과를 `PhysicalAssuranceDto`로 요약하지만, 이 값은 QR/NFC, active challenge, hardware-backed key, stationary node 관측과 함께 평가되어야 한다.

## 2. 제품 방향

### 1순위: 오프라인 티켓 인증

가장 좁고 검증 가능한 초기 데모다.

- 사용자는 행사장 근처에서만 티켓 바코드를 활성화한다.
- 주변의 이미 검증된 attendee 또는 stationary node가 witness가 된다.
- BLE 실패 시 QR/NFC active challenge로 fallback한다.
- 목표는 “암표 완전 차단”이 아니라 “스크린샷/계정 양도/GPS 조작 비용을 크게 올리는 것”이다.

### 2순위: 물류 교차 검증

엔터프라이즈 감사 로그로 수익화하기 쉽다.

- 배송자 기기, 고정 노드, 동료 기기 간 encounter receipt를 남긴다.
- 단일 GPS 조작을 막고 chain-of-custody 증거를 보강한다.
- 앱 백그라운드 제약은 foreground checkpoint UX로 흡수한다.

### 3순위: 오프그리드 정산망

기술적으로 매력적이지만 운영 복잡도가 높다.

- 재난/항공/선박 환경에서 로컬 receipt를 먼저 만들고 나중에 batch settlement한다.
- 현장 운영 규칙과 분쟁 처리 모델이 필요하므로 티켓/물류 데모 이후로 둔다.

## 3. 연구 방향

1. RF 릴레이 공격 synthetic campaign: relay-heavy, background-only, cluster-farm profile을 만들고 즉시 승인 차단 여부를 검증한다.
2. 다중 센서 Person Cluster synthetic model: 관성 데이터 상관관계와 RF 패턴을 원본 trace 없이 `cluster_confidence` prior로 추상화한다.
3. 압축 정산 연구: 로컬 receipt 다수를 batch root로 묶고, 공개 payload에는 nullifier와 commitment만 남기는 구조를 검증한다.

## 4. 다음 구현 순서

1. Synthetic Android/iOS/background/fallback/stationary profile을 simulator에 연결한다.
2. `apps/` 아래에 티켓 인증 데모를 만들고, 즉시 승인/보류/fallback UX를 먼저 완성한다.
3. Synthetic 릴레이 공격 campaign 보고서를 `reports/`에 추가한다.
4. 물류 교차 검증은 같은 SDK 계약으로 두 번째 demo profile로 추가한다.
5. L1/testnet 설계는 위 두 데모에서 false accept/false reject 수치가 나온 뒤 재개한다.
