# Simulation Visualization / Resume 사용법

긴 시뮬레이션은 `long-run` 명령으로 실행한다.

```powershell
python -m shakecheck_sim.cli long-run --runs 1000 --state-dir reports/long-run --report-every 25
```

생성 파일:

| 파일 | 역할 |
|---|---|
| `checkpoint.json` | 완료된 run 수, seed, aggregate 상태 |
| `events.jsonl` | timestamp가 포함된 scenario별 event log |
| `progress.html` | 브라우저에서 볼 수 있는 progress visualization |

## 중간 중단과 재개

같은 `--state-dir`를 다시 지정하면 기존 `checkpoint.json`을 읽고 이어서 실행한다.

예:

```powershell
python -m shakecheck_sim.cli long-run --runs 1000 --state-dir reports/long-run --stop-after 100
python -m shakecheck_sim.cli long-run --runs 1000 --state-dir reports/long-run
```

첫 번째 명령은 100 run 후 멈춘다. 두 번째 명령은 101번째 run부터 이어서 실행한다.

## Visualization

`progress.html`은 10초마다 자동 새로고침된다. 긴 시뮬레이션 중 브라우저로 이 파일을 열어두면 다음을 볼 수 있다.

- 전체 진행률
- scenario별 run 수
- 주요 decision 분포
- 평균 auth margin
- 평균 effective witness 수
- 평균 EV_attack

## 주의

`reports/long-run*/`는 실행 산출물이므로 git에 커밋하지 않는다.
