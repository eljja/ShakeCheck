# ShakeCheck 구현 준비 메모

작성일: 2026-05-07

이번 단계에서 문서 설계를 실행 가능한 검증 도구로 바꿨다.

## 구현된 것

| 영역 | 파일 | 설명 |
|---|---|---|
| 시뮬레이터 | `shakecheck_sim/simulator.py` | 지역 밀도, witness 기대값, 공격 기대값, 승인 판정 |
| 시나리오 | `shakecheck_sim/scenarios.py` | 16개 생활/고액/공격/채굴/복구 시나리오 |
| 경제식 | `shakecheck_sim/economics.py` | novelty, P_fake, EV_attack, 보증 한도, 보물찾기 reward |
| privacy primitive | `shakecheck_sim/privacy.py` | commitment, rotating pseudonym, nullifier |
| local proof | `shakecheck_sim/local_proof.py` | sender/receiver/witness receipt 생성과 검증 |
| CLI | `shakecheck_sim/cli.py` | 보고서 생성과 local proof demo |
| 테스트 | `tests/` | privacy/proof/simulator 기본 검증 |

## 실행 명령

```powershell
python -m shakecheck_sim.cli simulate --seed 42 --out reports/simulation-report-ko.md
python -m shakecheck_sim.cli local-proof --amount 12
python -m unittest discover -s tests
```

생성된 검증 보고서:

- `reports/simulation-report-ko.md`

현재 검증 결과:

```text
python -m unittest discover -s tests
Ran 8 tests
OK
```

local proof demo 결과:

```text
accepted: true
effective_witnesses: 3.0
public_receipt excludes raw location, raw RF, social graph, stable device IDs
```

시뮬레이터 seed 42 기준 요약:

| 구분 | 개수 |
|---|---:|
| 즉시 승인 | 3 |
| 보류/보호 승인 | 3 |
| 채굴 가능/제한 채굴 | 3 |
| 보호 복구 | 1 |
| 서비스 node 제한 | 1 |
| 거절 또는 별도 escrow | 5 |

## 현재 prototype의 의미

이 코드는 실제 결제망이 아니다.  
다음 질문을 빠르게 검증하기 위한 도구다.

1. 지역 밀도별로 signed witness가 충분히 나오는가?
2. ambient device는 context score로만 쓰는 구조가 유지되는가?
3. 반복 clique와 공모가 보상/승인에서 감쇠되는가?
4. 고액 거래가 즉시 final로 잘못 승인되지 않는가?
5. low-density 지역이 pending 또는 rescue mode로 자연스럽게 떨어지는가?
6. 원본 위치/RF/social graph 없이 proof가 구성되는가?

## 제품 개발 전 반드시 추가할 것

1. 실제 BLE/Wi-Fi/UWB signal collector.
2. 모바일 OS별 background 제한 실험.
3. ML-DSA/ML-KEM 또는 hybrid PQ crypto 적용.
4. ZK proof 또는 최소한 selective disclosure proof.
5. 실제 도시/농어촌 walk test dataset.
6. adversarial simulation: clique farm, relay, emulator, GPS spoofing.
7. fee controller 장기 Monte Carlo.
8. UX state: instant, pending, guarded, final, reversed.

## 개발 착수 판정

```text
Prototype development: start now
Public payment beta: not yet
Token launch: not yet
```

먼저 이 simulator의 파라미터가 실제 현장 데이터와 맞는지 확인해야 한다.  
그 다음에만 제한 지역 테스트넷을 논의할 수 있다.
