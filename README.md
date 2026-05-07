# ShakeCheck Simulator

ShakeCheck 가능성 검증을 위한 실행형 prototype이다.

포함 범위:

- 지역 밀도, witness, 공모, 신규성, 한도, 공격 기대값 시뮬레이터
- privacy-preserving local proof prototype
- rotating pseudonym, purpose-bound commitment, nullifier 모델
- 16개 기본 시나리오 검증
- 100년 수수료/채굴 유지 예시 보고서

실행:

```powershell
python -m shakecheck_sim.cli simulate --seed 42 --out reports/simulation-report-ko.md
python -m shakecheck_sim.cli local-proof --amount 12
python -m unittest discover -s tests
```

주의:

- 현재 로컬 proof의 서명은 Python 표준 라이브러리만 쓰기 위한 HMAC 기반 모델이다.
- 실제 제품에서는 ML-DSA/ML-KEM 또는 hybrid PQ crypto, OS별 BLE/Wi-Fi/UWB API, secure enclave/keychain 연동이 필요하다.
- 이 prototype의 목적은 mainnet 구현이 아니라 파라미터와 공격 모델을 빠르게 검증하는 것이다.

