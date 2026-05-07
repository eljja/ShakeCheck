# ShakeCheck 인구밀도 시나리오 검증 메모

작성일: 2026-05-06  
관련 문서: `shakecheck-feasibility-memo-ko.md`

## 1. 결론 요약

먼저 결론부터 적으면, `무작위 주변인 3 witness`를 기본 규칙으로 두는 것은 운영 범위가 너무 좁다.

1. `세계 평균`, `농어촌`, `미국 중부 저밀도`에서는 거의 불가능하다.
2. `도시 평균`도 그냥 되는 것이 아니라, `실제 근거리 유동인구`와 `앱 참여율`이 동시에 높아야 한다.
3. 따라서 ShakeCheck는 하나의 규칙으로 전 세계를 커버할 수 없고, 최소한 아래 3개 모드를 나눠야 한다.

- `고밀도 즉시 승인 모드`: 주변 witness 기반
- `상점/허브 보조 모드`: merchant 또는 고정형 local witness 보조
- `지연 정산 모드`: witness 부족 지역에서 후행 settlement 사용

핵심은 `지역 평균 인구밀도`보다 `결제 시점 30m 안에 실제로 몇 명이 있느냐`가 더 중요하다는 점이다.

## 2. 검증 모델

이번 검증에서는 가장 단순한 상한 모델을 쓴다.

### 2.1 기호

- `ρ`: 인구밀도, persons/km²
- `r`: handshake 탐색 반경
- `A(r) = πr² / 10^6`: km² 단위의 탐색 면적
- `E[P] = ρ A(r)`: 반경 내 기대 인원 수
- `p_e`: 한 사람이 `독립 witness 1개`로 실제 참여할 확률
- `E[W] = ρ A(r) p_e`: 기대 실효 witness 수

`p_e`는 아래를 한꺼번에 압축한 값이다.

- 기기가 실제로 휴대 중일 확률
- 앱 설치/활성화 확률
- BLE/Wi-Fi 사용 가능 확률
- 배터리/권한/네트워크 상태
- 프라이버시 동의 여부
- 동일 cluster 중복 제거 후 독립 witness로 남을 확률

### 2.2 판정식

`주변 witness 3명`을 충족하려면:

```text
ρ A(r) p_e >= 3
```

즉,

```text
p_e >= 3 / (ρ A(r))
```

또는 같은 말로,

```text
ρ >= 3 / (A(r) p_e)
```

### 2.3 반경 가정

두 가지 반경을 쓴다.

- `r = 15m`: 보수적 근접 witness
- `r = 30m`: 다소 낙관적인 탐색 반경

면적은 다음과 같다.

- `A(15m) ≈ 0.0007069 km²`
- `A(30m) ≈ 0.0028274 km²`

이 모델은 오히려 `낙관적 상한`에 가깝다. 실제로는 벽, 층간 분리, 방향성, 사용자 이동, 라디오 감쇠, 시간 동기화 실패가 있어 유효 witness 수는 더 줄어든다.

## 3. 입력값

### 3.1 네 가지 기본 예시

1. `세계 평균`
- World Bank `Population density (people per sq. km of land area) - World`
- 2022년 값 `61명/km²`

2. `도시밀집지역 예시`
- 서울시 공식 인구 `9,579,177명` (`2025 Q4`)
- 서울시 디지털트윈 S-Map 전체 면적 `605.23 km²`
- 계산 밀도: `9,579,177 / 605.23 = 15,827명/km²`

3. `농어촌지역 예시`
- 신안군 공식 인구 `44,162명`
- 신안군 공식 면적 `654.84 km²`
- 계산 밀도: `67.4명/km²`

4. `미국 중부 저밀도 예시`
- U.S. Census QuickFacts, Nebraska `Population per square mile, 2010 = 23.8`
- 환산 밀도: `23.8 / 2.58999 = 9.2명/km²`

### 3.2 참고용 추가 예시

`초고밀 도심 core`가 기본 도시 평균과 얼마나 다른지 보기 위해 Manhattan도 같이 본다.

- U.S. Census QuickFacts, New York County `Population per square mile, 2020 = 74,781.6`
- 환산 밀도: `28,873명/km²`

### 3.3 기기 수에 대한 보조 가정

Deloitte Netherlands `Digital Consumer Trends 2025`는 성숙 디지털 시장에서 다음 보유율을 제시한다.

- 스마트폰 `95%`
- 무선 이어버드/헤드폰 `68%`
- 스마트워치 `38%`

이를 단순 합산하면 `휴대 가능한 무선 라디오 약 2.01개/인`이 된다.  
하지만 ShakeCheck는 `기기 수`가 아니라 `독립 사람 수`를 세야 하므로, 이 값은 `raw radio abundance`를 보여줄 뿐 `실효 witness 수`를 보장하지 않는다.

## 4. 결과

### 4.1 반경 내 기대 인원 수

| 시나리오 | 밀도 (명/km²) | 15m 반경 기대 인원 | 30m 반경 기대 인원 |
| --- | ---: | ---: | ---: |
| 세계 평균 | 61.0 | 0.043 | 0.173 |
| 서울 평균 | 15,827.3 | 11.19 | 44.75 |
| 신안군 | 67.4 | 0.048 | 0.191 |
| Nebraska | 9.2 | 0.006 | 0.026 |
| Manhattan 참고 | 28,873.3 | 20.41 | 81.64 |

### 4.2 3 witness를 만들기 위해 필요한 참여율

`p_e >= 3 / (ρ A(r))`

| 시나리오 | 15m에서 필요한 참여율 | 30m에서 필요한 참여율 |
| --- | ---: | ---: |
| 세계 평균 | 6,957.6% | 1,739.4% |
| 서울 평균 | 26.8% | 6.7% |
| 신안군 | 6,293.3% | 1,573.3% |
| Nebraska | 46,186.0% | 11,546.5% |
| Manhattan 참고 | 14.7% | 3.7% |

이 표 하나로 이미 결론이 나온다.

- `세계 평균`, `신안군`, `Nebraska`는 `무작위 주변인 3 witness`가 구조적으로 불가능하다.
- `서울 평균`도 `15m 반경`에서는 너무 빡빡하고, `30m 반경`에서 `실효 참여율 6.7% 이상`이어야 한다.
- `Manhattan 급 초고밀 core`는 그나마 실전 가능성이 있다.

### 4.3 30m 반경에서 기대 witness 수

아래는 `실효 참여율 p_e`를 3%, 10%, 25%로 놓았을 때의 기대 witness 수다.

| 시나리오 | 30m 내 기대 인원 | `p_e=3%` | `p_e=10%` | `p_e=25%` |
| --- | ---: | ---: | ---: | ---: |
| 세계 평균 | 0.17 | 0.01 | 0.02 | 0.04 |
| 서울 평균 | 44.75 | 1.34 | 4.48 | 11.19 |
| 신안군 | 0.19 | 0.01 | 0.02 | 0.05 |
| Nebraska | 0.03 | 0.00 | 0.00 | 0.01 |
| Manhattan 참고 | 81.64 | 2.45 | 8.16 | 20.41 |

해석:

- `서울 평균`은 `p_e ≈ 10%` 정도면 `30m`에서 low-value `3 witness`가 가능하다.
- 하지만 `p_e ≈ 3%`면 서울 평균도 부족하다.
- 신안군과 Nebraska는 `25%` 참여율을 가정해도 부족하다.

### 4.4 "기기 수"는 많아 보여도 독립 witness는 적다

위의 `2.01개/인` 가정을 적용하면 30m 반경의 raw radio 수는 대략 아래와 같다.

| 시나리오 | 30m 내 기대 인원 | 30m 내 raw radio 수 |
| --- | ---: | ---: |
| 세계 평균 | 0.17 | 0.35 |
| 서울 평균 | 44.75 | 89.95 |
| 신안군 | 0.19 | 0.38 |
| Nebraska | 0.03 | 0.05 |
| Manhattan 참고 | 81.64 | 164.09 |

이 숫자는 겉보기엔 풍부해 보이지만, ShakeCheck는 같은 사람의 이어버드/워치/폰을 각각 witness로 인정하면 바로 무너진다.  
즉, `기기 수 증가`는 `독립 witness 수 증가`로 직결되지 않는다.

## 5. 각 시나리오 판정

### 5.1 세계 평균

판정: `무작위 주변인 witness 구조는 불가능`

이유:

- 30m 반경에도 평균 인원 수가 `0.17명`
- 3 witness를 만들려면 참여율이 `1,739%` 필요

의미:

- 전 세계 평균을 기준으로 프로토콜을 설계하면, 도시 핵심부 외에는 대부분 실패한다.
- 따라서 ShakeCheck의 base assumption을 `세계 평균 밀도`에 맞추면 안 된다.

### 5.2 도시밀집지역: 서울 평균

판정: `조건부 가능`

이유:

- 15m 반경은 평균 `11.19명`이라 `3 witness`에 필요한 참여율이 `26.8%`
- 30m 반경이면 평균 `44.75명`이라 `6.7%`면 가능

의미:

- `도시 평균`에서는 `30m 탐색 + 10% 수준의 실효 참여율`을 전제로 해야 low-value 3 witness가 돌아간다.
- 그러나 서울시 평균은 `지하철 역사`, `오피스 로비`, `주거지 골목`, `새벽 시간대`를 한데 섞은 평균이다.
- 실제 운영은 `도시 평균`이 아니라 `시간대별 micro-footfall`에 좌우된다.

즉, 서울 같은 도시에서도 `아무 곳에서나 아무 시간이나` 3 witness가 되는 것은 아니다.

### 5.3 농어촌지역: 신안군

판정: `무작위 주변인 witness 구조는 불가능`

이유:

- 30m 반경 기대 인원 `0.19명`
- 3 witness를 만들려면 참여율 `1,573%`

추가로, 행정안전부는 `2025년 3분기 인구감소지역`에서 `체류인구가 등록인구의 약 4.8배`라고 발표했다. 이를 신안군 같은 지역에 거칠게 적용하면 유효 밀도는 약 `323.7명/km²`까지 오를 수 있다.

그래도:

- 30m 반경 기대 인원은 `0.92명`
- 3 witness 필요 참여율은 여전히 `327.8%`

즉, 관광/계절 유입을 감안해도 `무작위 ambient 3 witness`는 어렵다.

의미:

- 농어촌은 `merchant witness`, `마을 허브`, `지역 cooperative witness`, `후행 settlement` 없이는 운영이 안 된다.
- 오히려 이런 지역은 `상점/버스정류장/보건소/면사무소` 같은 거점 witness가 더 현실적이다.

### 5.4 미국 중부 저밀도: Nebraska

판정: `무작위 주변인 witness 구조는 불가능`

이유:

- 30m 반경 기대 인원 `0.03명`
- 3 witness 필요 참여율 `11,546.5%`

의미:

- 자동차 중심 생활권, 넓은 주차장, 낮은 보행자 밀도 환경에서는 인구밀도 수치보다 실전 witness 확보가 더 나쁘다.
- 미국 중부형 환경은 `밀도 자체`보다 `보행 동선의 분산` 때문에 ShakeCheck에 특히 불리하다.

## 6. 운영 가능한 변수의 최소 조건

여기서부터는 ShakeCheck가 실제로 버티기 위한 `변수 조건`을 역산한다.

### 6.1 3 witness ambient mode

`30m`, `p_e = 10%`를 기준으로 하면:

```text
ρ >= 3 / (0.0028274 * 0.10) ≈ 10,610명/km²
```

즉:

- `도시 평균 이상`, 또는
- `역사/터미널/행사장/업무지구` 수준의 미시 밀도

가 있어야 한다.

권장 변수:

- `m_min = 3`
- 사용 가능 구간: `ρ_eff >= 10,000~12,000명/km²`
- 용도: `소액`, `즉시 승인`

### 6.2 2 witness assisted mode

같은 가정에서 `2 witness`는:

```text
ρ >= 2 / (0.0028274 * 0.10) ≈ 7,074명/km²
```

권장 변수:

- `m_min = 2`
- 단, `merchant anchor` 또는 `고정 witness hub` 1개 이상 요구
- 용도: `소액~중액`, `도시 외곽`, `캠퍼스`, `소형 상권`

### 6.3 deferred settlement mode

위 기준 이하에서는 ambient witness 기반 실시간 승인을 포기해야 한다.

권장 변수:

- `m_min = 0~1`
- 거래는 일단 locally signed
- 정산은 시간 지연, 추가 witness, 상점 witness, 또는 batch settlement로 처리
- 용도: `농어촌`, `미국 중부형 저밀도`, `심야 저유동 시간대`

## 7. 이 4개 외에 더 봐야 하는 시나리오

있다. 오히려 아래가 더 중요하다.

### 7.1 초고밀 업무지구 / 역세권 / 행사장

도시 평균보다 훨씬 중요하다. ShakeCheck가 가장 잘 동작할 수 있는 곳이다.

검토 이유:

- 서울 평균이 아니라 `강남역 출구`, `잠실 경기장`, `지하철 환승 구간` 같은 곳은 밀도가 급격히 높다.
- 3 witness ambient mode는 사실상 이런 장소를 중심으로 설계해야 한다.

### 7.2 자동차 중심 교외 상권

중간 정도 인구밀도여도 실제 보행 동선이 흩어져 있으면 witness가 거의 안 붙는다.

검토 이유:

- 넓은 주차장
- drive-through
- 사람 간 거리 큼
- 같은 면적 밀도라도 실전 witness 가능성은 도시형 보행 상권보다 훨씬 낮음

### 7.3 관광형 농어촌 / 계절형 체류인구 급증 지역

등록인구로만 보면 너무 낮게 나오지만, 체류인구는 급격히 튈 수 있다.

검토 이유:

- 해수욕장
- 항구
- 섬 축제
- 휴가철 펜션 밀집지

다만 위에서 계산했듯 `4.8배` 체류 보정으로도 ambient 3 witness는 여전히 어렵다.  
즉, `체류인구 상승`은 도움은 되지만 구조를 바꾸지는 못한다.

### 7.4 아파트 고층 주거지

등록 밀도는 높지만 실제 거리 기반 witness는 층간 분리와 clique 위험이 크다.

검토 이유:

- 같은 동 주민의 반복 clique
- 한 가족/이웃의 기기 다중 보유
- elevator/lobby만 순간적으로 혼잡

즉, 높은 밀도 자체가 곧 좋은 witness 품질을 뜻하지 않는다.

### 7.5 상점 결제와 순수 P2P를 분리해야 함

이건 별도 시나리오로 봐야 한다.

검토 이유:

- `merchant-present payment`는 고정 witness를 둘 수 있다.
- `pure P2P`는 주변 무작위 witness에 훨씬 더 의존한다.
- 둘을 같은 규칙으로 설계하면 둘 다 어중간해진다.

## 8. 설계에 반영해야 할 수정안

이번 검증을 반영하면, 기존 ShakeCheck 규칙은 아래처럼 바뀌어야 한다.

1. `주변 3인`을 전역 기본값으로 두지 말 것
- `고밀도 모드`에서만 기본값으로 사용

2. `인구밀도` 대신 `유효 공존 밀도 ρ_eff`를 사용할 것

```text
ρ_eff = ρ_base * f_time * f_place * f_transient
```

- `ρ_base`: 지역 기본 밀도
- `f_time`: 시간대 보정
- `f_place`: 역사/상가/주거지 같은 장소 보정
- `f_transient`: 관광/이벤트/체류인구 보정

3. 승인 규칙을 3단계로 나눌 것

- `Ambient-3`: 고밀도 즉시 승인
- `Assisted-2`: merchant/hub 보조
- `Deferred-0/1`: 저밀도 후행 정산

4. `기기 수`는 보조 신호로만 사용할 것
- 핵심은 `독립 cluster 수`
- 한 사람의 여러 기기는 redundancy일 뿐 witness 수 증가로 보지 말 것

## 9. 최종 판단

네 가지 기본 예시를 기준으로 보면:

- `세계 평균`: 운영 불가
- `도시밀집지역(서울 평균)`: 조건부 운영 가능
- `농어촌지역(신안군)`: ambient witness 운영 불가
- `미국 중부 저밀도(Nebraska)`: 운영 불가

즉, ShakeCheck는 `전 세계 어디서나 같은 규칙으로 동작하는 현장 witness 코인`이 아니라,

> `고밀도 지역에서는 witness 기반 즉시 승인, 저밀도 지역에서는 허브/상점/지연 정산을 섞어 쓰는 적응형 결제 프로토콜`

로 정의를 바꿔야 현실성이 생긴다.

## 10. 참고 자료

1. World Bank, `Population density (people per sq. km of land area) - World`, most recent year 2022.  
   https://data.worldbank.org/indicator/EN.POP.DNST?locations=1W
2. Seoul Metropolitan Government, `Population of Seoul`, Q4 2025.  
   https://english.seoul.go.kr/seoul-views/meaning-of-seoul/4-population/
3. Seoul Metropolitan Government, `Virtual Seoul (S-Map)`, total area `605.23 km²`.  
   https://english.seoul.go.kr/policy/smart-city/spatial-data/
4. Shinan-gun Office, `Household/Population`, total population `44,162`.  
   https://eng.shinan.go.kr/home/eng/intro/status/status_06
5. Shinan-gun Office, `Administrative District`, size `654.84 km²`.  
   https://eng.shinan.go.kr/home/eng/intro/status/status_05
6. U.S. Census Bureau QuickFacts, `Nebraska`, population per square mile `23.8` (2010).  
   https://www.census.gov/quickfacts/geo/chart/NV/POP060210
7. U.S. Census Bureau QuickFacts, `New York County, New York`, population per square mile `74,781.6` (2020).  
   https://www.census.gov/quickfacts/fact/table/newyorkcountynewyork/POP010210
8. Deloitte Netherlands, `Digital Consumer Trends 2025 preview`.  
   https://www.deloitte.com/content/dam/assets-zone2/nl/en/docs/industries/technology-media-telecommunications/2025/deloitte-nl-digital-consumer-trends-preview.pdf
9. 행정안전부, `인구감소지역 20곳에서 체류인구의 1인당 평균 카드사용액 등록인구 넘어섰다`, 2026-02-24.  
   https://www.mois.go.kr/frt/bbs/type010/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000008&nttId=123986
