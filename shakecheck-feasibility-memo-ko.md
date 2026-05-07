# ShakeCheck 타당성 메모 v0

작성일: 2026-05-05  
범위: 프로토콜 구조와 수학 모델 초안만 포함. 토큰 발행량, 규제, 사업 계획은 제외.

## 1. 한 줄 판정

`ShakeCheck`는 `조건부 가능`하다. 다만 조건은 명확하다.

1. `handshake 신규성`만으로 합의를 끝내면 안 된다.
2. `기기 수`가 아니라 `사람에 가까운 독립성`을 추정하는 보정 계층이 반드시 필요하다.
3. `즉시 승인층`과 `압축 정산층`을 분리한 2단 구조가 사실상 필수다.
4. `양자내구성 서명`을 거래마다 다수 witness와 함께 원장에 직접 싣는 1계층 구조는 성능상 매우 불리하다.

핵심 결론은 단순하다. `새로운 무선 접촉`은 계산력 대신 사용할 수 있는 희소 자원 후보이지만, 그것만으로는 곧바로 `사람 중심 탈중앙화`가 되지 않는다. 반드시 `반복 접촉 감쇠`, `동일 소유 기기군 감쇠`, `공모 clique 감쇠`, `물리 계층 검증`이 함께 들어가야 한다.

## 2. 문제 정의와 목표

ShakeCheck가 풀고자 하는 문제는 기존 암호화폐의 세 가지 구조적 한계를 동시에 건드린다.

첫째, `비트코인형 PoW`는 이론상 개방적이어도 실제로는 대규모 전력, ASIC, 운영 효율을 가진 채굴 주체가 유리하다. 이는 `개인이 주력`이 되는 참여 구조와 충돌한다.

둘째, `고속 체인`은 빠르더라도 검증 자원이 다시 소수 고성능 검증자 쪽으로 기울기 쉽다. 속도만 높이고 참여 장벽을 낮추지 못하면, 탈중앙화의 실패를 다른 방식으로 반복할 수 있다.

셋째, `양자내구성`을 강하게 요구하면 키와 서명 크기가 커진다. 이 점은 계정 보안에는 유리하지만, 거래 처리량과 메시지 크기에는 부담이 된다. 따라서 `모든 witness 서명을 L1에 직접 기록`하는 방식은 매우 비효율적일 가능성이 높다.

ShakeCheck의 목표는 다음 다섯 가지다.

1. 계정 보안과 세션 보안이 양자내구성을 가질 것
2. 개인 기기가 중심이므로 고연산 경쟁 채굴을 피할 것
3. 사용자 체감 결제 승인은 카드 결제나 고속 체인에 가까울 것
4. 채굴/인증의 핵심 자원을 `새로운 무선 handshake`로 둘 것
5. `기기 수`가 아니라 `독립적인 참여자 수`가 영향력을 갖도록 설계할 것

여기서 중요한 설계 원칙은 다음이다.

- 목표는 `1인 1표`의 완전한 증명이 아니다.
- 현실적으로 가능한 목표는 `사람 근사(person approximation)`다.
- 실제 계측 단위는 사람(person)이 아니라 `기기(device)`다.
- 따라서 모든 규칙은 `기기 관측값 -> 사람 근사치`로 사상하는 보정 함수를 가져야 한다.

## 3. 유사 사례와 차별점

ShakeCheck는 완전히 전례 없는 발상은 아니다. 하지만 기존 사례를 그대로 가져오면 실패한다.

| 사례 | 가져올 점 | 버릴 점 또는 한계 |
| --- | --- | --- |
| Helium Proof-of-Coverage | 물리 세계의 무선 커버리지를 경제적 증거로 사용한 점. witness 수와 밀도에 따라 보상을 조정한 점. 온체인에 모든 witness를 싣지 않고 oracle/오프체인 검증을 활용한 점. | 고정형 핫스팟 중심이다. `개인 휴대 기기`의 일상적 접촉을 직접 합의 자원으로 쓰지는 않는다. |
| Nodle | 스마트폰을 저전력 edge node로 활용하고 BLE 접촉을 경제적 자원으로 삼은 점. CPU/배터리 부담을 낮춘 점. | 결제 최종성 자체를 주변 witness quorum에 직접 연결하지는 않는다. |
| Idena | 돈이 아니라 `개별 인간의 독립성`을 합의 정당성의 중심에 두려는 철학. 저비용 개인 참여 지향. | handshake 기반이 아니다. 검증 행위가 실시간 결제 승인 구조가 아니라 주기적 ceremony에 가깝다. |
| BrightID | 소규모 그룹과 사회 그래프로 `유일성`을 추정하는 접근. `3인 정도의 작은 그룹`도 기본 단위가 될 수 있다는 통찰. | 사회 그래프 검증은 결제 현장의 초저지연 승인 메커니즘이 아니다. 오프라인 관계와 초저지연 결제는 다른 문제다. |
| 무선 Sybil/PoL 연구 | 물리 계층 채널 특성, 위치 증명, witness presence, distance-bounding, clique 탐지를 함께 써야 한다는 점. | 단일 방어 기법 하나로는 충분하지 않다. RSSI 같은 약한 신호 하나만 믿으면 공격 면이 너무 넓다. |

ShakeCheck의 차별점은 다음 한 문장으로 요약된다.

> `거래 승인` 자체를 `handshake 신규성`과 `주변 witness의 독립성`에 직접 연결하려는 점이 기존 사례와 가장 다르다.

그러나 바로 그 차별점 때문에, ShakeCheck는 기존 코인보다 더 강한 `Sybil 방어`, `공모 방어`, `위치/근접성 위조 방어`가 필요하다.

## 4. 왜 단순한 1계층 체인은 어려운가

이 부분은 ShakeCheck의 설계를 거의 결정한다.

NIST FIPS 204에 따르면 ML-DSA 서명 크기는 다음과 같다.

- `ML-DSA-44`: 2,420 bytes
- `ML-DSA-65`: 3,309 bytes
- `ML-DSA-87`: 4,627 bytes

NIST FIPS 203에 따르면 ML-KEM 크기는 다음과 같다.

- `ML-KEM-768` encapsulation key: 1,184 bytes
- `ML-KEM-768` ciphertext: 1,088 bytes

Solana 공식 문서는 트랜잭션 최대 직렬화 크기를 `1,232 bytes`로 둔다. 즉, `ML-DSA-44`의 서명 하나만으로도 Solana의 단일 패킷 예산을 초과한다.

이를 ShakeCheck에 그대로 대입하면 다음이 된다.

- witness가 3명이고 송신자와 수신자까지 모두 개별 PQ 서명을 싣는다면, 서명만으로 최소 `2,420 x 5 = 12,100 bytes`
- `ML-DSA-65`를 쓰면 서명만으로 `3,309 x 5 = 16,545 bytes`

여기에는 공개키, 메타데이터, 위치/시간 증거, nonce, 수수료 정보가 포함되지도 않았다.

따라서 다음 결론은 사실상 강제된다.

1. `즉시 승인층`은 로컬 또는 근거리 네트워크에서 작동해야 한다.
2. L1 또는 최종 정산층에는 `모든 witness 서명`이 아니라 `압축된 증명`, `집계 서명`, `committee attestation`, `분쟁용 증거`만 올라가야 한다.
3. ShakeCheck는 철학적으로는 `handshake 코인`일 수 있어도, 구현적으로는 `witness 기반 로컬 승인 + 후행 settlement` 구조를 가져야 한다.

이 점은 Helium이 witness 보고와 보상 계산을 오프체인 oracle로 분리한 이유와 매우 유사하다. 물리 세계 증명을 그대로 온체인에 모두 싣는 방식은 곧 병목이 된다.

## 5. 시스템 모델

### 5.1 기본 객체

세 객체를 분리한다.

- `device d`: 하나의 독립 무선기기
- `person cluster p`: 장기적으로 같은 사람에게 속한 것으로 추정되는 기기군
- `account a`: 결제/보상/키 관리를 위한 계정

관계는 일반적으로 다음이다.

- 한 사람은 여러 기기를 가질 수 있다.
- 한 기기는 시점에 따라 하나의 person cluster에 속한다고 추정한다.
- 하나의 계정은 하나 또는 여러 기기와 연결될 수 있지만, 결제 시점에는 `활성 기기(active device)` 하나가 서명 주체가 된다.

즉, `기기 수 = 사람 수`가 아니다. 이 오차를 수용하는 것이 설계의 출발점이다.

### 5.2 접촉 이력과 신규성 함수

기기 `i`와 `j`의 과거 접촉 시각을 `T_{ij} = {t_1, t_2, ..., t_n}`이라 하자.

먼저 가중 접촉 기억값을 정의한다.

```text
M_ij(t) = Σ_k exp(-(t - t_k) / τ_m)
```

여기서 `τ_m`은 접촉 기억의 감쇠 시간 상수다.

이제 pairwise 신규성을 다음처럼 둔다.

```text
N_ij(t) = exp(-α M_ij(t))
```

해석은 간단하다.

- 처음 만나는 두 기기라면 `M_ij(t) ≈ 0` 이므로 `N_ij(t) ≈ 1`
- 짧은 시간 안에 자주 반복 접촉하면 `M_ij(t)`가 커져 `N_ij(t)`는 0으로 수렴
- 한동안 만나지 않으면 과거 항이 지수적으로 희미해져 `N_ij(t)`가 다시 회복

즉, 사용자가 원한 `최초 1, 반복 시 0 근처로 감쇠, 장기 미사용 시 회복` 조건을 가장 단순하게 만족한다.

### 5.3 동일 소유 기기군 페널티

기기 여러 대를 가진 한 사람이 자신의 기기끼리 handshake를 반복해 채굴하는 것을 막아야 한다.

기기 `i`, `j`가 같은 person cluster에 속할 확률을 `P_same(i,j)`라 두고, 군집 독립성 계수를 다음처럼 정의한다.

```text
I_ij = 1 - P_same(i,j)
```

`I_ij`는 0에 가까울수록 같은 사람일 가능성이 높다는 뜻이다.

이제 실효 신규성을 다음처럼 수정한다.

```text
N'_ij(t) = N_ij(t) * I_ij^β
```

여기서 `β > 1`이면 같은 소유 기기군에 대한 페널티가 빠르게 커진다.

핵심은 `신규 handshake`가 아니라 `독립적인 사람에 가까운 신규 handshake`를 보상해야 한다는 점이다.

### 5.4 witness 기여도

거래 `tx`에서 송신자를 `s`, 수신자를 `r`, witness 집합을 `W = {w_1, ..., w_m}`이라 하자.

각 witness `w`의 기여도를 다음처럼 둔다.

```text
q_w = min(N'_ws, N'_wr) * D_w * L_w * U_w
```

각 항의 의미는 다음과 같다.

- `min(N'_ws, N'_wr)`: witness가 송신자와 수신자 모두에 대해 충분히 새로운가
- `D_w`: witness 다양성 계수. 다른 witness들과 같은 person cluster이거나 같은 clique이면 작아진다.
- `L_w`: 위치/시간 일관성 계수. 너무 먼 지점, 불가능한 이동 속도, 비정상 지연이면 작아진다.
- `U_w`: 물리 계층 독립성 계수. 채널 특성, RSSI 패턴, CSI, BLE/Wi-Fi fingerprint, challenge-response 결과 등으로 계산한다.

이때 `U_w`가 없으면, BLE 광고나 Wi-Fi MAC 위조만으로 가짜 witness를 만들 수 있어 시스템은 쉽게 무너진다.

### 5.5 거래 승인 점수

거래 승인 점수는 다음처럼 둔다.

```text
S_tx = ω_s N'_sr + ω_r N'_rs + Σ_(w∈W) ω_w q_w
```

여기서 예시 시작값은 다음 정도가 적당하다.

- `ω_s = 1.2`
- `ω_r = 1.2`
- `ω_w = 0.9`

최대 점수는 witness 수에 따라 달라지지만, 중요한 것은 `raw count`가 아니라 `실효 점수`다.

또한 실효 witness 수를 다음처럼 별도로 둔다.

```text
m_eff = Σ_(w∈W) D_w * U_w
```

이는 witness가 3명 있어도 사실상 한 사람의 여러 기기이거나 하나의 공모 clique이면 `m_eff`가 크게 떨어지도록 하기 위함이다.

### 5.6 승인 조건

승인 조건은 단순 고정값보다 `금액`과 `리스크`에 따라 움직여야 한다.

정규화 거래 금액을 `a`라 하고, 위험 등급을 `r ∈ {0,1,2}`라 두면:

```text
Θ(a, r) = θ_0 + θ_1 ln(1 + a) + η_r
```

예시 시작값:

- `θ_0 = 4.0`
- `θ_1 = 0.6`
- `η_0 = 0.0`  (소액)
- `η_1 = 0.8`  (중간)
- `η_2 = 1.6`  (고액)

최종 승인 조건:

```text
Approve(tx) iff S_tx >= Θ(a, r) and m_eff >= m_min(a, r)
```

예시 시작값:

- 소액 거래: `m_min = 3.0`
- 중간 거래: `m_min = 4.0`
- 고액 거래: `m_min = 5.0`

여기서 중요한 결론은 다음이다.

- `주변 3인`은 출발점으로는 가능하다.
- 그러나 `항상 3인`은 아니다.
- `총 신규성 5` 같은 고정 규칙도 아이디어 수준에서는 직관적이지만, 실제 시스템 규칙으로는 너무 경직적이다.

ShakeCheck는 `사람 밀도`, `거래 금액`, `위험`, `관측 품질`에 따라 동적으로 문턱값을 바꿔야 한다.

## 6. 왜 "5기기면 충분"이 위험한가

이 부분이 가장 중요하다.

Cisco Annual Internet Report는 2023년 전 세계 평균 `devices and connections per capita`를 `3.6`으로 제시했다. 다만 이 값에는 가정용/고정형 장치도 섞여 있으므로, 이를 그대로 `개인이 휴대하는 기기 수`로 쓸 수는 없다.

보다 보수적으로 보아도 Deloitte Netherlands 2025 조사에서 소비자 기기 보유율은 다음과 같다.

- 스마트폰 `95%`
- 무선 이어버드/헤드폰 `68%`
- 스마트워치 `38%`

이 세 항목만 단순 기대값으로 더하면 `0.95 + 0.68 + 0.38 = 2.01`이다. 즉, 휴대 가능한 개인 무선기기만 보수적으로 잡아도 `평균 2개 안팎`은 자연스럽다. 여기에 태블릿, 노트북, 차량, e-bike, 기타 웨어러블이 붙으면 `3~4개`를 가진 사용자는 드물지 않다.

따라서 다음이 성립한다.

1. `총 5기기`는 `1~2명의 사람`이 충족할 수 있다.
2. `송신 1 + 수신 1 + 주변 3`을 기기 수로만 세면, 실제로는 `독립적인 5명`이 아닐 수 있다.
3. 따라서 규칙은 `5대의 기기`가 아니라 `4개 이상 독립 cluster` 또는 그에 준하는 entropy 조건으로 바뀌어야 한다.

초기 권장 조건은 다음 정도가 합리적이다.

- 소액 거래:
  - 송신자 cluster 1개
  - 수신자 cluster 1개
  - witness는 `최소 3기기`이되, `최소 2개의 추가 person cluster`에서 나와야 함
  - 총 독립 cluster 수는 `최소 4`
- 중간 이상 거래:
  - witness `4~5기기`
  - 총 독립 cluster 수 `최소 5`
  - 독립성 점수와 공간/시간 일관성 강화

즉, `3 witness`는 저가치 결제의 최소 출발점으로는 쓸 수 있지만, `항상 충분한 조건`으로 고정하면 안 된다.

## 7. 보상 함수 초안

거래 보상 총량을 `R_tx`라 하자.

먼저 반복 clique에 대한 감쇠항을 둔다.

```text
C_tx(t) = Σ_h exp(-(t - t_h) / τ_c)
```

여기서 `h`는 `같은 cluster 조합` 또는 `매우 유사한 witness 조합`이 등장한 과거 거래들이다.

이제 감쇠된 총 보상을:

```text
R'_tx = R_tx * exp(-μ C_tx(t))
```

로 둔다.

즉, 늘 같은 사람들끼리 같은 구조로 거래를 반복하면 보상은 빠르게 줄어든다.

분배는 다음처럼 둔다.

```text
R_sender   = λ_s R'_tx
R_receiver = λ_r R'_tx
R_witness  = λ_w R'_tx
```

단,

```text
λ_s + λ_r + λ_w = 1
```

예시 시작값:

- `λ_s = 0.15`
- `λ_r = 0.15`
- `λ_w = 0.70`

witness 내부 분배는 균등이 아니라 기여도 비례:

```text
R_w(w) = λ_w R'_tx * q_w / Σ_(u∈W) q_u
```

이 구조의 의도는 명확하다.

- 송신/수신도 경제적 동기를 가져야 한다.
- 하지만 채굴/검증의 핵심은 주변 witness이므로 witness 비중이 더 커야 한다.
- 다만 반복 공모 조합은 `R'_tx` 자체를 줄여 경제성이 사라지도록 해야 한다.

## 8. 붕괴 조건과 방어 조건

### 8.1 Sybil 공격: 한 사람이 많은 기기를 들고 다니는 경우

이 공격은 ShakeCheck에서 가장 자연스러운 공격이다. 오늘날 한 사람이 스마트폰, 이어버드, 워치, 태블릿, 차량 기기 등을 동시에 가질 수 있기 때문이다.

방어 조건:

- `P_same(i,j)`를 추정하는 person-cluster 계층이 필수
- 같은 cluster 내부 handshake는 `N'_ij`에서 강하게 감쇠
- 같은 cluster 조합의 반복 거래는 `R'_tx`에서 추가 감쇠
- 특정 cluster가 동시에 만들어낼 수 있는 실효 witness 수 `m_eff` 상한 필요

필수 불등식:

```text
Cost_sybil_quorum > Expected_gain_fraud
```

여기서 비용은 단순 하드웨어 가격만이 아니라, 서로 다른 움직임 패턴, RF fingerprint, 시간/공간 일관성, 난수 challenge 대응을 모두 만족시켜야 하는 운영 비용까지 포함해야 한다.

### 8.2 공모 witness 공격: 늘 같은 3명이 붙는 경우

사용자 제안의 `주변 3인`은 직관적이지만, 바로 이 공격에 취약하다. 같은 셋이 서로 번갈아 witness가 되면 장기적으로 작은 clique가 채굴을 독식할 수 있다.

방어 조건:

- `D_w`에서 clique 반복 감쇠
- `R'_tx`에서 조합 반복 감쇠
- witness 조합 entropy가 낮은 거래는 threshold를 자동 상향

필수 불등식:

```text
Marginal_reward_repeated_clique < Marginal_reward_new_independent_encounter
```

즉, 시스템은 `늘 같은 사람끼리 반복`하는 것보다 `새로운 독립 접촉`이 더 유리해야 한다.

### 8.3 가짜 근접성 공격: 릴레이/재전송/에뮬레이터

BLE 광고 패킷이나 Wi-Fi 식별자만 믿으면 쉽게 우회된다.

방어 조건:

- 왕복 지연 기반 challenge-response
- 다중 라디오 관측치 결합(BLE + Wi-Fi Direct 등)
- 물리 계층 채널 특성 또는 CSI/RSSI 시계열 비교
- 불가능한 이동 속도/동시성 탐지
- 분쟁 시 원시 관측값 일부를 제출할 수 있는 감사 경로

단순 RSSI만으로는 불충분하다. 최근 PoL 연구와 무선 Sybil 연구는 `증인(witness)`, `분산 서명`, `거리/시간 경계`, `채널 특성`의 결합이 필요함을 시사한다.

### 8.4 도시 과밀 지역 편향

사람이 많은 지역은 witness를 쉽게 모으고, 시골은 어렵다. 이를 그대로 두면 시스템은 도시에서만 잘 돌아가고 저밀도 지역을 배제한다.

방어 조건:

- `m_min`과 `Θ(a,r)`를 지역 밀도에 따라 조정
- 저밀도 지역은 witness 수를 줄이는 대신 settlement 지연과 보증금 요건을 높이는 방식 사용
- Helium처럼 `과밀 지역 감쇠`, `희소 지역 보정`을 보상 함수에 도입

### 8.5 저밀도 지역 배제

아주 적은 사람만 있는 곳에서 실시간 결제 승인을 항상 요구하면 사용성이 무너진다.

방어 조건:

- 소액 거래는 `2 witness + 지연 settlement` 허용
- 고액 거래는 추가 witness 확보 전까지 `보류 승인(pending)` 처리
- 네트워크 혼잡도와 주변 밀도 기반 적응형 정책 도입

## 9. 권장 아키텍처 초안

### 9.1 계정 보안

- 장기 계정 서명: `ML-DSA`
- 근거리 세션 키 합의: `ML-KEM`
- 실제 대용량 데이터/채널 암호화: 대칭키(AEAD)

이는 `계정 신원`과 `세션 보호`를 분리하기 위함이다.

### 9.2 2단 승인 구조

`Layer A: 로컬 handshake witness 승인층`

- 송신자와 수신자가 근거리 세션 수립
- 주변 witness가 challenge-response와 근접성 증거 생성
- 로컬에서 `S_tx`, `m_eff`, cluster entropy 계산
- 저지연으로 `승인`, `보류`, `거절` 판정

`Layer B: 압축 정산층`

- 승인된 거래를 배치로 모음
- witness 전부의 원시 서명 대신 압축된 증명, attestation, dispute digest만 게시
- 분쟁 발생 시에만 세부 증거 공개

이 구조를 쓰면 사용자 체감 승인 속도와 양자내구성 보안을 동시에 다루기 쉬워진다.

### 9.3 최종 원장 유지 방식

ShakeCheck의 철학은 `계산량이 아닌 다수의 참여`지만, 최종 원장에는 그래도 질서가 필요하다.

따라서 현실적인 선택지는 다음 중 하나다.

1. 경량 BFT committee
2. rollup/validium 형태의 압축 정산
3. 외부 고속 체인 위 settlement layer

핵심은 `handshake 신규성`이 `거래 승인 자원`이 될 수는 있어도, `원장 전체의 모든 순서 정하기`까지 단독으로 맡기기는 어렵다는 점이다.

## 10. 수치 예시

아래 예시는 규칙의 감을 잡기 위한 것으로, 최종 파라미터가 아니다.

가정:

- `ω_s = 1.2`
- `ω_r = 1.2`
- `ω_w = 0.9`
- 소액 거래 threshold `Θ = 4.0`
- 소액 거래 최소 실효 witness 수 `m_eff >= 3.0`

### 시나리오 A: 정상 소액 결제

상황:

- 송신자와 수신자는 최근 자주 만나지 않았음
- witness 3명은 서로 다른 person cluster
- 물리 계층과 위치/시간 일관성 양호

예시 값:

```text
N'_sr = 0.88
N'_rs = 0.88
q_w1 = 0.74
q_w2 = 0.78
q_w3 = 0.73
```

그러면:

```text
S_tx = 1.2*0.88 + 1.2*0.88 + 0.9*(0.74 + 0.78 + 0.73)
     = 1.056 + 1.056 + 2.025
     = 4.137
```

`4.137 >= 4.0` 이므로 승인 가능.

### 시나리오 B: 공모형 반복 결제

상황:

- 늘 같은 5개 기기가 반복 거래
- 신규성이 많이 소모됨
- witness 다양성 낮음

예시 값:

```text
N'_sr = 0.26
N'_rs = 0.26
q_w1 = 0.20
q_w2 = 0.17
q_w3 = 0.18
```

그러면:

```text
S_tx = 1.2*0.26 + 1.2*0.26 + 0.9*(0.20 + 0.17 + 0.18)
     = 0.312 + 0.312 + 0.495
     = 1.119
```

threshold에 한참 못 미치므로 거절.

추가로 반복 clique 페널티 때문에 보상 `R'_tx`도 크게 줄어든다.

### 시나리오 C: 한 사람이 여러 기기를 동원한 공격

상황:

- 한 사람이 스마트폰, 워치, 이어버드, 태블릿, 차량 기기를 동원
- raw count는 5기기를 채웠지만 대부분 같은 person cluster

예시 값:

```text
N_sr = 0.90
N_rs = 0.90
I_ij ≈ 0.25  (동일 소유 가능성 큼)
β = 2
```

그러면 송수신 신규성은 대략:

```text
N'_sr ≈ 0.90 * 0.25^2 = 0.056
N'_rs ≈ 0.056
```

witness도 비슷하게 `D_w`, `U_w`에서 크게 깎여 실효 기여도가 0에 가까워진다. raw witness 수는 3이라도 `m_eff`는 `1 미만`까지 떨어질 수 있다.

즉, `5기기`는 충족해도 `독립성`이 없으므로 실패해야 한다.

## 11. 설계상 핵심 제안

현재 아이디어를 붕괴 없이 살리려면 다음 규칙이 사실상 필요하다.

1. `handshake 신규성`은 pairwise 접촉 기억값의 지수 감쇠 함수로 정의한다.
2. `사람 근사`를 위해 person cluster 추정 계층을 별도로 둔다.
3. `주변 3인`은 출발점일 뿐 고정 규칙이 아니라 적응형 규칙이어야 한다.
4. 승인 조건은 `총점 S_tx`와 `실효 witness 수 m_eff`를 동시에 만족해야 한다.
5. witness 보상은 균등 분배가 아니라 `q_w` 기여도 비례여야 한다.
6. 반복 clique는 신규성과 보상 둘 다에서 감쇠해야 한다.
7. BLE/Wi-Fi 식별자만 믿지 말고 물리 계층 검증을 결합해야 한다.
8. 온체인에는 전 witness의 PQ 서명을 직접 싣지 말고 압축 정산층을 둬야 한다.
9. 채굴 보상은 결제 금액과 분리하고, 별도 `Proof-of-Shake` 채굴 증명으로 계산해야 한다.

## 12. 최종 결론

ShakeCheck는 `실제로 무너질 수 있는 매우 위험한 아이디어`이면서도, 동시에 `잘 다듬으면 독창적인 프로토콜 연구 주제`가 될 수 있다.

판정은 `조건부 가능`이다.

가능하려면 다음 전제가 필요하다.

1. `1계층 전부 온체인` 환상을 버릴 것
2. `5기기 = 5명`처럼 해석하지 않을 것
3. `사람 근사`를 위한 cluster 추정과 공모 감쇠를 핵심 알고리즘으로 둘 것
4. `신규성`을 단순 카운트가 아니라 `시간-빈도-독립성` 함수로 둘 것
5. `도시/저밀도 편향`을 적응형 문턱값으로 완화할 것

반대로 아래 전제가 없으면 불가능에 가깝다.

- 동일 소유 기기군을 강하게 감쇠하는 메커니즘
- 공모 clique의 한계수익을 0에 가깝게 보내는 보상 설계
- 릴레이/에뮬레이터를 막는 물리 계층 증거
- 로컬 승인과 후행 정산을 분리한 다층 구조

즉, ShakeCheck의 본질은 `새로운 handshake를 채굴한다`가 아니라 아래 문장에 더 가깝다.

> `독립적인 사람들 사이에서 새롭게 발생하는 물리적 접촉의 희소성`을 결제 승인 자원으로 바꾸는 시스템

이 정의를 끝까지 유지할 수 있다면, ShakeCheck는 기존 PoW/PoS와 다른 방향의 연구 가치가 있다.

## 13. 다음 단계 제안

다음 문서는 아래 순서가 맞다.

1. `person cluster 추정 규칙` 초안
2. `handshake 프로토콜 메시지 흐름도`
3. `위치/근접성 위조 공격 모델` 상세화
4. `수치 시뮬레이션용 파라미터 범위` 정의
5. `로컬 승인층 / settlement층` 메시지 포맷 분리
6. `Proof-of-Shake` 채굴 챌린지와 발행량 모델 설계

## 14. 참고 자료

1. NIST, `FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard`, 2024.  
   https://csrc.nist.gov/pubs/fips/203/final
2. NIST PDF, `FIPS 203`, Table 3 sizes.  
   https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf
3. NIST, `FIPS 204: Module-Lattice-Based Digital Signature Standard`, 2024.  
   https://csrc.nist.gov/pubs/fips/204/final
4. NIST PDF, `FIPS 204`, Table 2 sizes.  
   https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf
5. Helium Docs, `Proof-of-Coverage`.  
   https://docs.helium.com/iot/proof-of-coverage
6. Helium Docs, `IOT Proof-of-Coverage Roadmap`.  
   https://docs.helium.com/iot/proof-of-coverage-roadmap
7. Helium Docs, `MOBILE Proof of Coverage`.  
   https://docs.helium.com/mobile/proof-of-coverage
8. Nodle Docs, `Nodle SDK`.  
   https://docs.nodle.com/nodle-sdk
9. Idena, `Proof-of-Person blockchain`.  
   https://www.idena.io/
10. BrightID, `FAQ` and `About`.  
   https://www.brightid.org/faq/  
   https://www.brightid.org/about
11. Solana Docs, `Transactions` and `Transaction Structure`.  
   https://solana.com/docs/core/transactions  
   https://solana.com/docs/core/transactions/transaction-structure
12. Cisco, `Annual Internet Report`.  
   https://www.cisco.com/site/us/en/solutions/annual-internet-report/index.html
13. Deloitte Netherlands, `Digital Consumer Trends 2025 preview`.  
   https://www.deloitte.com/content/dam/assets-zone2/nl/en/docs/industries/technology-media-telecommunications/2025/deloitte-nl-digital-consumer-trends-preview.pdf
14. Vasudeva and Sood, `Survey on sybil attack defense mechanisms in wireless ad hoc networks`, Journal of Network and Computer Applications, 2018.  
   https://doi.org/10.1016/j.jnca.2018.07.006
15. Xiao et al., `Channel-Based Detection of Sybil Attacks in Wireless Networks`, IEEE TIFS, 2009.  
   https://doi.org/10.1109/TIFS.2009.2026454
16. Pournaras, `Proof of witness presence: Blockchain consensus for augmented democracy in smart cities`, JPDC, 2020.  
   https://doi.org/10.1016/j.jpdc.2020.06.015
17. Zafar et al., `MobChain: Three-Way Collusion Resistance in Witness-Oriented Location Proof Systems Using Distributed Consensus`, Sensors, 2021.  
   https://doi.org/10.3390/s21155096
18. Brito et al., `Decentralized Proof-of-Location systems for trust, scalability, and privacy in digital societies`, Scientific Reports, 2025.  
   https://doi.org/10.1038/s41598-025-04566-4
