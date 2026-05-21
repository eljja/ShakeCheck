# Synthetic Simulation 운영 원칙

작성일: 2026-05-21

ShakeCheck 시뮬레이터의 목표는 실측 로그 재현이 아니라, 가상 데이터만으로 실제 구동 경로를 끝까지 검증하는 것이다. 따라서 Android/iOS 기기에서 수집한 원본 RF 로그를 기다리지 않고, OS 제약과 제품 가정을 반영한 synthetic prior를 사용한다.

## 1. 왜 synthetic prior인가

- 실측 데이터가 없어도 `instant`, `pending`, `fallback`, `escrow` 경로가 end-to-end로 작동하는지 검증할 수 있다.
- 릴레이 공격, background scan 불확실성, person cluster 불확실성을 시나리오 parameter로 강제할 수 있다.
- 실제 앱 개발 전에도 “어떤 조건에서 즉시 승인을 포기해야 하는가”를 반복 검산할 수 있다.

## 2. 반영한 플랫폼 가정

공식 문서 기준으로 Android와 iOS 모두 background Bluetooth를 제품 가정의 중심에 두면 안 된다.

- Android는 background BLE 사용 자체는 가능하지만, process 생존, `PendingIntent`, foreground service/background start 제한 같은 운영 제약을 받는다.
- iOS는 background mode를 선언해도 scan/advertise 동작이 foreground와 다르며, discovery coalescing, scan interval 증가, 짧은 background 처리 시간이 전제된다.

그래서 simulator는 다음 profile을 둔다.

| profile | 의도 |
|---|---|
| `android_foreground` | Android foreground active shake |
| `android_background` | Android background passive 관측 |
| `ios_foreground` | iOS foreground active shake |
| `ios_background` | iOS background passive 관측 |
| `qr_nfc_fallback` | 고액/복구/티켓용 active challenge fallback |
| `stationary_node` | 행사장/상점/물류 거점 고정 노드 |

## 3. Synthetic 데이터 흐름

```text
Scenario + RegionProfile
-> SyntheticPlatformProfile
-> SyntheticEncounter
-> PhysicalAssurance
-> ScenarioResult
-> report / monte-carlo / long-run
```

`SyntheticEncounter`는 다음 값을 생성한다.

| 값 | 의미 |
|---|---|
| `observation_count` | 가상 scan window에서 관측된 장비 수 |
| `distinct_vendor_buckets` | vendor diversity proxy |
| `rssi_spread` | 거리/환경 다양성 proxy |
| `relay_resistance` | 릴레이/원거리 수집 공격 저항도 |
| `cluster_confidence` | 같은 사람 다중 기기가 아닐 가능성 |
| `platform_reliability` | OS/profile/scan 신뢰도 |
| `physical_assurance` | SDK와 공유하는 종합 physical score |

## 4. GUI 사용

시뮬레이터는 정적 HTML GUI를 생성할 수 있다.

```powershell
python -m shakecheck_sim.cli gui --runs 80 --out reports/simulator-gui.html
```

생성된 HTML은 서버 없이 브라우저에서 바로 열 수 있다. GUI에서 가능한 작업은 다음과 같다.

- run seed offset 선택
- synthetic campaign 선택: baseline, relay-heavy, cluster-farm, background-only, low-density bootstrap, ticket gate, logistics checkpoint
- scenario, decision, synthetic platform profile 필터
- minimum physical assurance 슬라이더 조정
- Policy Lab에서 즉시 승인 physical gate, P_fake 상한, attack EV 상한 조정
- Policy preset 선택: permissive, balanced, strict, venue gate, research hardline
- Policy Blockers chart로 auth margin, physical gate, P_fake, attack EV 중 무엇이 차단 원인인지 확인
- Preset Sensitivity chart로 같은 visible row가 정책 프리셋별로 얼마나 통과/차단되는지 비교
- auth margin, attack EV, physical assurance 기준 정렬
- row 클릭 후 relay resistance, cluster confidence, platform reliability 상세 확인
- 선택한 scenario가 모든 run에서 얼마나 안정적인지 `Scenario Stability` timeline으로 확인
- 선택한 scenario를 모든 campaign에 걸쳐 비교하는 `Scenario Campaign Compare`
- visible row CSV/JSON export
- campaign matrix에서 전체 run 기준 instant/reject/unsafe/friction 비교
- URL hash로 현재 필터 상태 저장 및 `Copy share link`로 공유

## 5. 판정 원칙

Payment 시나리오는 `auth_score`가 threshold를 넘더라도 physical gate가 약하면 `INSTANT_OK`가 될 수 없다. 이 경우 simulator는 pending/fallback/escrow로 보낸다.

즉, 이 시뮬레이터는 “BLE가 충분히 많이 잡혔다”를 검증하지 않는다. “가상 관측 조건 전체가 즉시 승인에 충분한가”를 검증한다.

## 6. 다음 확장

1. campaign별 unsafe instant와 friction proxy를 Monte Carlo 리포트에도 반영한다.
2. custom campaign editor를 GUI에 추가한다.
3. 티켓/물류 전용 scenario family를 기본 scenario set과 분리한다.
4. GUI에서 campaign/scenario 비교 결과를 markdown 리포트에도 요약한다.
