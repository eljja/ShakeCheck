# ShakeCheck 개인 PC 금고 구조

작성일: 2026-05-06  
대상: Windows PC, macOS PC, 홈서버, 개인 NAS

## 1. 결론

고정형 PC는 채굴보다 `개인 금고(vault)` 역할에 더 적합하다.  
모바일 기기는 일상 결제에 편하고, PC는 큰 금액을 안전하게 보관하고 고위험 거래를 2차 승인하는 데 적합하다.

핵심 구조:

```text
Mobile Wallet = hot wallet / daily spending
PC Vault = cold-ish vault / policy co-signer
Recovery Set = 계정 복구와 도난 대응
```

목표:

1. 모바일 도난 시 큰 금액 보호
2. 피싱/사기 결제 방지
3. 고액 거래 2중 승인
4. 계정 복구와 emergency freeze
5. 사용자는 일상 소액 결제를 계속 빠르게 사용

## 2. 기본 원칙

PC Vault는 일반 Stationary Node와 다르다.

| 구분 | Stationary Node | Personal PC Vault |
| --- | --- | --- |
| 목적 | 네트워크 서비스 제공 | 개인 자산 보호 |
| 수익 | 가능 | 직접 수익보다 보안 가치 |
| 공개성 | 일부 공개 role | 비공개 개인 장치 |
| 위치 | anchor면 등록 가능 | 위치 공개 불필요 |
| 책임 | 서비스 proof | 개인 정책 승인 |

PC Vault는 네트워크가 보증자로 강제 지정하는 장치가 아니다.  
오직 소유자가 등록한 계정의 공동 서명자 또는 정책 관리자다.

## 3. 지갑 계층

ShakeCheck 계정은 세 잔액 계층을 가져야 한다.

| 계층 | 용도 | 승인 방식 |
| --- | --- | --- |
| `Daily Wallet` | 소액 일상 결제 | 모바일 단독 가능 |
| `Guarded Wallet` | 중간 금액 | 모바일 + PC 정책 승인 |
| `Vault Wallet` | 큰 금액 보관 | PC + 지연 시간 + 선택적 recovery quorum |

예시 한도:

| 계층 | 일일 한도 | 거래당 한도 | 승인 |
| --- | ---: | ---: | --- |
| Daily | 20 V | 5 V | 모바일 단독 |
| Guarded | 200 V | 50 V | 모바일 + PC |
| Vault | 제한 없음 | 정책 기반 | PC + time lock + recovery |

이 값은 초기 예시다. 계정 신뢰도와 사용자 설정에 따라 달라질 수 있다.

## 4. 2중 결재 구조

고위험 거래는 모바일 서명만으로 충분하지 않다.

기본식:

```text
SpendAllowed(tx) iff
  MobileSignatureValid(tx)
  and PolicyAllows(tx)
  and (
    amount <= DailyLimit
    or PCVaultSignatureValid(tx)
  )
```

더 엄격한 Vault 지출:

```text
VaultSpendAllowed(tx) iff
  PCVaultSignatureValid(tx)
  and TimeLockExpired(tx)
  and RiskScore(tx) <= R_max
  and OptionalRecoveryQuorumApproves(tx)
```

해석:

- 소액은 모바일만으로 빠르게 처리
- 중간 이상은 PC가 공동 서명
- 큰 금액은 시간 지연과 복구 quorum까지 요구

## 5. 정책 엔진

PC Vault는 단순히 “승인/거절”만 하지 않는다. 사용자가 정한 정책을 실행한다.

정책 예시:

```text
Policy(tx) =
  amount <= MaxPerTx
  and DailySpent + amount <= MaxDaily
  and ReceiverTrust >= MinReceiverTrust
  and RiskScore(tx) <= MaxRisk
  and NotNewReceiverOrDelay(tx)
  and GeoRiskAllowed(tx)
```

사용자 설정 예시:

- 새 수신자에게는 24시간 지연
- 50 V 이상은 PC 확인 필요
- 200 V 이상은 2일 time lock
- 새 기기 등록 후 7일간 출금 제한
- 야간 고액 송금 제한
- 해외/비정상 위치에서 Vault 출금 제한

## 6. 도난/사기 방어

### 6.1 모바일 도난

공격자가 휴대폰을 훔쳐도:

- Daily Wallet 한도까지만 즉시 사용 가능
- Guarded/Vault 자금은 PC 서명 없이는 이동 불가
- 이상 거래는 PC와 recovery contact에 알림

### 6.2 피싱 결제

피싱 사이트가 모바일 서명을 유도해도:

- PC Vault가 수신자 평판, 새 주소 여부, 금액, 시간대를 확인
- 정책 위반이면 공동 서명 거부
- 사용자는 PC 화면에서 거래 내용을 독립적으로 확인

### 6.3 악성 앱

모바일 앱이 변조되어도:

- PC Vault는 별도 장치에서 tx intent를 다시 표시
- 수신자, 금액, 수수료, expiry, risk class를 확인
- tx hash만 보여주지 말고 사람이 읽을 수 있는 거래 내용을 보여줘야 한다

### 6.4 PC 자체 감염

PC도 감염될 수 있다. 따라서 PC Vault는 완전한 cold wallet은 아니다.

방어:

- OS secure enclave/TPM/Secure Enclave/Keychain 사용
- transaction simulation
- 고액 거래 time lock
- recovery quorum
- 별도 hardware security key 선택 지원
- vault key export 금지

## 7. 키 구조

권장 키 구조:

```text
AccountRoot
  ├── MobileSpendKey
  ├── PCVaultKey
  ├── RecoveryKeySet
  └── PolicyKey
```

거래별 서명 조건:

| 거래 | 필요한 키 |
| --- | --- |
| 소액 daily spend | `MobileSpendKey` |
| 중간 guarded spend | `MobileSpendKey + PCVaultKey` |
| vault withdrawal | `PCVaultKey + TimeLock + optional RecoveryKeySet` |
| 정책 변경 | `PCVaultKey + delay` |
| 새 모바일 등록 | `PCVaultKey + recovery delay` |

양자내구성:

- 장기 계정 서명은 `ML-DSA`
- 모바일/PC 세션 키 합의는 `ML-KEM`
- PC Vault는 장기 키 보관 장치이므로 키 백업/복구 정책이 매우 중요

## 8. Time Lock

고액 거래는 바로 나가지 않게 한다.

```text
if amount > VaultInstantLimit:
    status = Scheduled
    execute_after = now + Delay(amount, risk)
```

지연 함수:

```text
Delay(amount, risk) =
  D_min + a * log(1 + amount) + b * risk
```

예시:

| 위험 | 금액 | 지연 |
| --- | ---: | ---: |
| 낮음 | 50 V | 10분 |
| 중간 | 200 V | 2시간 |
| 높음 | 1000 V | 24시간 |
| 새 수신자 | 1000 V | 48시간 |

Time lock의 목적은 공격을 완전히 막는 것이 아니라, 사용자가 알아차릴 시간을 주는 것이다.

## 9. Emergency Freeze

PC Vault 또는 recovery quorum은 계정을 얼릴 수 있어야 한다.

```text
FreezeAllowed iff
  PCVaultSignature
  or RecoveryQuorum >= q
```

freeze 효과:

- Daily Wallet 제외 또는 포함 선택 가능
- 고액 출금 중지
- 새 수신자 등록 중지
- 보류 거래 capture 중지

긴급 해제:

```text
UnfreezeAllowed iff
  PCVaultSignature
  and TimeDelay
  and RecoveryQuorumOptional
```

## 10. Recovery Set

PC를 잃어버리면 자산을 영구히 잃으면 안 된다.  
하지만 복구가 너무 쉬우면 공격자가 복구로 훔친다.

권장:

```text
RecoveryQuorum = 2 of 3
or 3 of 5
```

구성:

- 개인 hardware key
- 가족/신뢰 연락처
- 변호사/기관 보관
- 보조 PC
- 암호화된 seed backup

복구는 즉시 실행되면 안 된다.

```text
RecoveryDelay = 7~30 days
```

그 사이 기존 PC Vault나 사용자가 이의를 제기할 수 있어야 한다.

## 11. PC Vault와 보증자 역할의 차이

PC Vault가 있다고 해서 자동 보증자가 되는 것은 아니다.

| 역할 | 자기 돈 위험 | 타인 거래 관여 | 기본값 |
| --- | --- | --- | --- |
| PC Vault | 자기 자산 보호 | 없음 | 개인 전용 |
| Guarantor Vault | 예치한 보증금 위험 | 있음 | 명시적 opt-in |
| Stationary Node | 서비스 보증금 위험 | 네트워크 서비스 | 선택적 |

중요:

```text
PersonalVaultBalance cannot be used as GuarantorBond unless explicit opt-in.
```

개인 금고 잔액을 네트워크가 자동 보증에 쓰면 재산권 침해다.

## 12. 사용자 경험

일반적인 사용 흐름:

1. 모바일에서 결제 생성
2. 소액이면 즉시 완료
3. 중간 금액이면 PC에 승인 요청
4. PC 화면에 수신자/금액/위험/수수료 표시
5. 사용자가 승인하면 PC 공동 서명
6. 고액이면 scheduled 상태로 들어감
7. 지연 시간 동안 취소 가능

PC가 꺼져 있으면:

- Daily Wallet은 계속 사용 가능
- Guarded/Vault 지출은 대기
- 사용자가 설정한 backup co-signer가 있으면 대체 가능

## 13. 수익 구조와 보상

개인 PC Vault 자체는 수익 기능이 아니라 보안 기능이다.  
하지만 아래 방식으로 간접 보상은 가능하다.

1. 보험료 할인
- PC Vault 사용자는 사기 손실 위험이 낮으므로 보증/보험 수수료가 낮아짐

2. 수수료 할인
- 고위험 거래가 줄어 settlement risk가 낮아지므로 일부 수수료 할인 가능

3. Stationary Node와 병행
- 사용자가 원하면 같은 PC에서 별도 Stationary Node 역할을 opt-in 가능
- 단, PC Vault 키와 Stationary Node 키는 완전히 분리

4. 보증자 vault와 병행
- 사용자가 명시적으로 별도 보증 vault를 만들면 보증 수익 가능
- 개인 Vault 자산과 보증 Vault 자산은 분리

## 14. 무결성 조건 업데이트

PC Vault를 쓰는 계정의 지출 조건:

```text
SpendIntegrity(tx) =
  CryptoValid(tx)
  and BalanceHeld(tx)
  and NonceUnique(tx)
  and PolicyAllows(tx)
  and RequiredSignersPresent(tx)
```

고액 거래:

```text
HighValueSpendIntegrity(tx) =
  SpendIntegrity(tx)
  and PCVaultSignatureValid(tx)
  and TimeLockExpired(tx)
  and NotFrozen(account)
```

도난 방어:

```text
MaxTheftLoss_mobile =
  DailyWalletBalance
  + PendingDailyLimit
```

즉, 모바일만 털렸을 때의 최대 손실을 수학적으로 제한할 수 있다.

## 15. 최종 결론

일반 PC를 개인 금고처럼 쓰는 방식은 ShakeCheck와 잘 맞는다.

핵심은 아래 분리다.

```text
Mobile = 빠른 소액 결제
PC Vault = 큰 금액 보호와 정책 승인
Recovery Set = 분실/도난 대응
Stationary Node = 선택적 네트워크 수익
Guarantor Vault = 명시적 opt-in 보증 수익
```

이 구조를 쓰면:

- 모바일 도난 피해는 daily 한도로 제한된다.
- 고액 사기 결제는 PC 2차 승인과 time lock으로 막는다.
- 사용자는 일상 결제 속도를 잃지 않는다.
- 개인 재산은 명시적 동의 없이 보증이나 네트워크 서비스에 사용되지 않는다.

## 16. 다음 구현 항목

1. PC Vault 등록 프로토콜
2. 계정별 spending policy schema
3. 모바일-PC pairwise ML-KEM 세션
4. 공동 서명 거래 포맷
5. time lock 상태 전이
6. emergency freeze / unfreeze
7. recovery quorum 프로토콜
8. Windows/macOS secure storage 요구사항
