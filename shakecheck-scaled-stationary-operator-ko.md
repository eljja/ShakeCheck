# ShakeCheck 대규모 고정 인프라 사업자 역할과 제한

작성일: 2026-05-07

## 1. 결론

ShakeCheck에는 별도 특권 시장 주체가 필요하지 않다.  
하지만 현실 사회에서는 대규모 유동성, 사용자 진입로, 수탁 금고, 상점 정산, 법정화폐 연결을 제공하는 사업자가 생길 수 있다.

이 주체는 별도 권력 계층이 아니라 다음처럼 정의한다.

> 대규모 고정 인프라 사업자는 거대화된 Stationary Node + 다중 사용자 PC Vault + 유동성 서비스 사업자다.

즉, 개인 고정 PC와 같은 역할군에 속한다. 차이는 규모, 고객 자산 수탁, 시장 연결성이다.

```text
Personal PC Vault -> 개인 자산 보호
Stationary Node -> 네트워크 서비스 제공
Scaled Operator -> 대규모 Stationary Node + Custodial Vault + Liquidity Desk
```

해도 되는 일:

- 법정화폐 온보딩/off-ramp
- 가격 발견
- 유동성 공급
- 대량 settlement gateway
- 기관/고객 custody
- merchant 정산
- 자기 자본 기반 보증/보험 시장 참여
- 대규모 StationaryService 제공

하면 안 되는 일:

- 채굴 독점
- witness 대체
- personhood/독립성 판정
- governance 지배
- 고객 잔액을 임의 보증금으로 사용
- 보유량만으로 합의 권력 확보

## 1.1 개인 PC와의 대응 관계

| 개인/소규모 역할 | 대규모 형태 | 추가 제한 |
| --- | --- | --- |
| PC Vault | Custodial Vault | 고객 자산 분리, proof-of-reserves |
| Stationary Node | Infrastructure Node | 보상 cap, 감사, 장애 책임 |
| Home/Shop Anchor | Merchant Settlement Network | 고객 동의, 위치 privacy |
| Guarantor Vault | Operator-Owned Guarantor Vault | 고객 자산 사용 금지 |
| Relay/Storage Node | 대규모 relay/storage service | 독점 방지 |
| Personal Policy Engine | 고객별 risk/withdrawal policy | 사용자의 출금권 보장 |

핵심:

```text
ScaledOperatorRole = ScaledStationaryRole + CustodyRisk + LiquidityRisk
```

따라서 역할 종류는 개인 PC와 같지만, 위험과 감사 조건은 더 크다.

## 2. 필요한 현실적 이유

### 2.1 법정화폐 진입로

대부분의 사용자는 처음부터 P2P로 코인을 얻지 않는다.

필요:

- 원화/USD/EUR 입금
- 카드/은행 이체
- 상점 정산
- 세금/회계 자료

대규모 인프라 사업자는 이 부분에서 유용하다.

### 2.2 가격 발견

ShakeCheck가 결제 수단이 되려면 가격 기준이 필요하다.

역할:

- 기준 가격
- 유동성
- bid/ask spread 감소
- merchant 환산 가격 제공

단, 가격 발견이 합의 권력으로 이어지면 안 된다.

### 2.3 유동성 완충

채굴 보상, 거래 수수료, merchant 정산이 실제 경제와 연결되려면 유동성이 필요하다.

제공 가능 기능:

- 즉시 환전
- 스테이블 자산 페어
- merchant settlement
- treasury management

## 3. 허용 역할

### 3.1 Fiat Gateway

외부 자산과 ShakeCheck 사이의 gateway가 될 수 있다.

```text
Fiat / Stablecoin <-> Scaled Operator <-> ShakeCheck
```

조건:

- 출금은 온체인 proof 필요
- 준비금 증명 필요
- 사용자의 ShakeCheck 신원/채굴 권한과 사업자 계정은 분리

### 3.2 Liquidity Provider

대규모 사업자 또는 market maker는 유동성을 제공할 수 있다.

수익:

- spread
- market making fee
- merchant conversion fee

제한:

- 유동성 공급량이 witness 권한으로 바뀌면 안 됨
- 거래량 조작은 채굴 보상과 분리

### 3.3 Custodial Vault

일부 사용자는 자기 키를 관리하지 못한다. 수탁 금고는 현실적으로 존재할 것이다.

허용:

- 수탁 보관
- 기관용 cold storage
- 보험/감사

필수 조건:

- 고객 잔액 분리
- proof-of-reserves
- 출금 가능성 증명
- 내부 장부와 ShakeCheck 원장 구분

### 3.4 Merchant Settlement Provider

상점은 매번 코인을 보유하고 싶지 않을 수 있다.

역할:

- ShakeCheck 수취
- 법정화폐 정산
- 환율 lock
- 회계 리포트

이 역할은 현실 결제 확산에 중요하다.

### 3.5 Institutional Guarantor

대규모 사업자는 자기 자본으로 보증자가 될 수 있다.  
다만 일반 고객 자산을 보증금으로 쓰면 안 된다.

허용 조건:

```text
OperatorGuarantorValid iff
  OwnCapitalBondLocked
  and CustomerAssetsExcluded
  and ProofOfReservesValid
  and ExposureLimitSatisfied
  and CollusionEV < 0
```

즉, 자기 자본 또는 별도 보증 vault만 사용 가능하다.

## 4. 하면 안 되는 역할

### 4.1 합의 권력 획득 금지

ShakeCheck의 핵심은 계산량/자본량이 아니라 사람과 실제 접촉의 신규성이다.

따라서:

```text
OperatorBalance does not increase ConsensusPower
```

많은 코인을 보유해도:

- 채굴 확률 증가 없음
- witness 점수 증가 없음
- person cluster 독립성 증가 없음

### 4.2 채굴 보상 독점 금지

내부 장부 거래는 채굴 보상 대상이 아니어야 한다.

```text
InternalOperatorTrade != ProofOfShake
```

내부 장부에서 거래가 많이 일어나도:

- 신규 Shake 없음
- witness 없음
- 물리적 link 없음
- 채굴 보상 없음

### 4.3 고객 자산 자동 보증 금지

고객 예치금을 보증금으로 쓰면 도덕적 해이가 생긴다.

금지:

```text
CustomerDeposits cannot be used as GuarantorBond
```

가능:

```text
OperatorOwnCapitalVault can be used as GuarantorBond
```

### 4.4 governance 지배 제한

보유량으로 governance를 지배하면 자본 기반 중앙화가 생긴다.

제한:

- 사업자 주소 voting cap
- custody 주소와 사용자 실소유권 분리 투표
- governance는 coin balance만이 아니라 personhood/participation 기반 가중치 사용

## 5. 리스크

| 리스크 | 설명 | 방어 |
| --- | --- | --- |
| 유동성 독점 | 가격과 출금 통제 | 다중 사업자, DEX, 출금 강제 |
| 수탁 리스크 | 고객 자산 유용 | proof-of-reserves, segregated account |
| 거래량 조작 | 내부 거래량 조작 | 채굴과 거래량 분리 |
| governance 장악 | 보유량으로 정책 지배 | voting cap |
| 보증자 공모 | 특정 수신자와 공모 | own-capital bond, exposure cap |
| 출금 중단 | 사용자 자산 동결 | self-custody 우선, withdrawal proof |

## 6. ShakeCheck 계층 분리

이 주체는 별도 합의 계층이 아니라, Stationary role의 특수 확장이다.

```text
Layer 0: ShakeCheck protocol
Layer 1: local witness / Proof-of-Shake
Layer 2: settlement / committee / storage
Layer 2S: stationary node / PC vault / scaled operator infrastructure
Layer X: external market interface / fiat gateway
```

중요:

- 기술 역할은 Layer 2S에 속한다.
- 법정화폐/시장 연결은 Layer X에 속한다.
- Layer X가 없어도 프로토콜은 작동해야 한다.
- 규모가 커져도 Layer 0~2를 지배하면 안 된다.

## 7. 수익 모델

합법적으로 돈을 벌 수 있는 방식:

1. 매매 수수료
2. 환전 spread
3. merchant 정산 수수료
4. 기관 custody 수수료
5. 자기 자본 기반 보증 수수료
6. market making
7. 회계/세무 API

받으면 안 되는 보상:

- Proof-of-Shake 채굴 보상
- 일반 witness 보상
- 고객 자산을 이용한 보증 수익
- 내부 거래량 기반 네트워크 보상

## 8. 좋은 점

이런 대규모 사업자는 다음 문제를 해결한다.

1. 신규 사용자가 코인을 쉽게 얻음
2. 상점이 가격 변동을 피함
3. 채굴 보상을 현금화할 수 있음
4. 세금/회계 처리가 쉬워짐
5. 기관 참여가 가능해짐
6. 보증자 시장에 자기 자본을 공급할 수 있음

다만 이 이점은 프로토콜 권력을 갖지 않을 때만 유효하다.

## 9. 의존을 줄이는 방법

1. self-custody 기본값
2. 모바일/PC Vault 제공
3. P2P swap 지원
4. DEX gateway 허용
5. merchant direct settlement
6. proof-of-reserves 요구
7. 사업자 주소 governance cap
8. internal trade는 채굴 보상 제외

## 10. 최종 결론

대규모 고정 인프라 사업자는 ShakeCheck에서 별도 신뢰 원천이 아니다.  
가장 깔끔한 정의는 `거대화된 개인 고정 PC 역할 + 시장 연결 사업자`다.

```text
Scaled Operator =
  ScaledStationaryNode
  + CustodialVault
  + LiquidityDesk
  + FiatGateway
  + MerchantSettlement

Scaled Operator != consensus
Scaled Operator != mining
Scaled Operator != personhood
Scaled Operator != automatic guarantor
```

고래가 되는 것은 막기 어렵다.  
하지만 고래가 된 사업자를 “특권 합의자”가 아니라 “큰 Stationary/Custody 사업자”로 제한할 수는 있다.

핵심 규칙:

> 대규모 고정 인프라 사업자는 ShakeCheck의 시장 인프라일 수는 있지만, ShakeCheck의 신뢰 원천이 되면 안 된다.

## 11. 다음 구현 항목

1. scaled operator address registry
2. proof-of-reserves interface
3. customer asset segregation proof
4. operator-owned guarantor vault 규칙
5. internal trade mining exclusion
6. operator governance cap
7. merchant settlement API
8. fiat gateway risk model
