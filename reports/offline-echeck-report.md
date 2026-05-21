# Offline e-Check / TEE Conflict Simulation

목적: 인터넷 단절 상태에서 발행된 e-Check가 정산 계층에 뒤늦게 도착할 때, 동일 TEE serial 충돌을 어떻게 판정해야 하는지 검증한다.

## 핵심 가정

- 실제 TEE는 이 모듈에 구현되어 있지 않다. 여기서는 `offline_balance`, `counter`, `signature`를 가진 TEE 유사 상태기계로 모델링한다.
- 동일 발행자와 동일 serial의 e-Check가 2개 이상 도착하면 이중지불 충돌로 본다.
- 자동 정산은 더 조밀한 witness, RF entropy, spatio-temporal density, hardware assurance를 가진 수표를 우선한다.
- 점수 차이가 작으면 자동 승인하지 않고 dispute로 보류한다.

## 수식

`I_check = 0.26 W + 0.22 E_rf + 0.24 D_st + 0.18 H + 0.10 F`

`W = 1 - exp(-0.55 * independent_witnesses)`

## 데모 결과

| receiver | status | integrity | accepted | slashed | reason |
|---|---:|---:|---:|---:|---|
| receiver-real | ACCEPTED_CONFLICT_WINNER | 0.885 | 35.00 | 52.50 | highest spatiotemporal integrity |
| receiver-colluder | REJECTED_DOUBLE_SPEND | 0.363 | 0.00 | 0.00 | same TEE serial lost conflict resolution |

## 개발 방향 판정

Offline e-Check는 소프트웨어 서명만으로는 충분하지 않다. 배포 전에는 Android StrongBox, Apple Secure Enclave, TPM 계열의 monotonic counter/rollback 방어 가능성을 실제 기기에서 확인해야 한다. 다만 정산 계층의 충돌 판정 로직은 이 시뮬레이터처럼 `serial uniqueness + integrity score + bond slashing`으로 먼저 검증할 수 있다.
