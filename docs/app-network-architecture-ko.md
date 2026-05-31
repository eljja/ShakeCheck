# ShakeCheck 5-App Network Architecture

작성일: 2026-05-27

## 1. 앱 구성

ShakeCheck 앱은 5개 실행체로 시작한다.

| 앱 | 역할 | 1차 목표 |
|---|---|---|
| Android handheld | 이동형 wallet/witness/hunt/local relay | BLE 실측, blind treasure, sensor CSV |
| Apple handheld | 이동형 wallet/witness/hunt/local relay | foreground hunt, Secure Enclave 연동 준비 |
| Windows stationary | PC Vault/stationary witness/relay | 고액 co-sign, 개인 금고 |
| Linux stationary | stationary witness/relay/calibration | 지역/랩/커뮤니티 테스트 node |
| macOS stationary | PC Vault/stationary witness/relay | Apple 생태계 vault와 calibration |

handheld 앱은 “서버”이기도 하다. 다만 공개 서버가 아니라, 로컬 proof를 만들고 주변 peer와 handshake하며 pending receipt를 relay하는 제한 서버다.

## 2. 공통 프로토콜

모든 앱은 `shakecheck_sdk.app_protocol`의 계약을 공유한다.

```text
AppNodeManifest
TreasureEpochContract
AppRole
NodeMode
```

공개 payload에는 아래만 포함한다.

- node id
- role
- supported modes
- protocol version
- optional local endpoint
- hardware key / active challenge capability
- privacy policy marker

금지:

- raw GPS
- raw BLE/Wi-Fi identifier
- MAC/BSSID/SSID
- social graph
- stable device hardware id

## 3. 게임 루프

```text
Epoch commitment published
Handheld scans nearby rotating pseudonyms
Local blind treasure match
Physical score gate
Proof-of-Encounter receipt
Reward claim or pending review
```

보물은 좌표가 아니라 암호화된 조우다. 위치 힌트는 coarse bucket까지만 허용한다.

## 4. 앱별 최소 구현

### Android handheld

- BLE scan/advertise
- `BlindTreasureMatcher`
- `HandheldServerState`
- sensor calibration CSV export
- wallet/pending receipt UI는 다음 단계

### Apple handheld

- SwiftUI foreground hunt shell
- `BlindTreasureMatcher`
- `AppNodeManifest`
- sensor calibration CSV export
- CoreBluetooth/NearbyInteraction adapter는 다음 단계

### Stationary servers

공통 Python package `shakecheck_stationary`를 사용한다.

- `StationaryServerConfig`
- `StationaryServerState`
- platform-specific manifest
- CLI status endpoint
- local HTTP server
- privacy-safe JSONL store
- receipt/eCheck/calibration ingest endpoint

현재 HTTP API:

```text
GET  /status
POST /ingest/receipt
POST /ingest/echeck
POST /ingest/calibration
```

`POST /ingest/*`는 파일럿에서도 pairing token을 요구해야 한다.

```text
X-ShakeCheck-Token: <local pairing token>
```

`GET /status`는 공개 manifest와 큐 상태만 반환하며 pairing token을 반환하지 않는다.

pairing flow:

```text
stationary: python -m shakecheck_stationary.cli pairing-code --platform linux --node-id linux-dev
handheld: scan deeplink or QR payload
handheld: build StationaryRelayEndpoint(base_url, ingest_token)
stationary: run serve with the same ingest token
```

pairing payload는 만료 시간을 포함한다. handheld는 만료된 pairing payload를 거절해야 한다.

모든 ingest payload는 raw GPS, raw BLE/Wi-Fi identifier, MAC/BSSID/SSID, social graph marker를 포함하면 거절한다.

필수 payload schema:

| endpoint | required fields | idempotency key |
|---|---|---|
| `/ingest/receipt` | `event_id`, `nullifier` | `receipt:{event_id}:{nullifier}` |
| `/ingest/echeck` | `issuer_id`, `serial`, `amount`, `nullifier` | `echeck:{issuer_id}:{serial}:{nullifier}` |
| `/ingest/calibration` | `session_id`, `environment_group`, `relay_resistance`, `verdict` | `calibration:{session_id}` |

동일 key가 다시 들어오면 중복 저장하지 않고 duplicate로 응답한다. handheld 앱은 네트워크 재시도 시 이 응답을 성공으로 처리해야 한다.

rate limit:

- 기본값은 token/client bucket 기준 분당 60개 POST다.
- 초과 시 `429 rate_limited`를 반환한다.
- handheld 앱은 exponential backoff로 재시도해야 하며, 무한 재시도는 금지한다.

handheld relay client:

| HTTP status | 앱 처리 |
|---:|---|
| 202 | accepted 또는 duplicate. 둘 다 성공 처리 |
| 400 | schema/privacy 오류. payload 생성 버그로 보고 수정 |
| 401 | pairing 만료 또는 token 오류. 재페어링 필요 |
| 429 | rate limit. backoff 후 제한된 횟수만 재시도 |
| network error | 로컬 큐에 보관 후 나중에 재전송 |

handheld local outbox:

- 기본 큐 크기는 256개로 제한한다.
- `429`와 network error만 재시도한다.
- `401`, `400`, 일반 reject는 재시도하지 않는다.
- 중복 id는 큐에 다시 넣지 않는다.
- 큐가 가득 차면 가장 오래된 항목부터 제거한다.

아직 남은 작업:

- dashboard
- vault approval UI
- pairing token rotation and QR-based pairing
- pairing QR rendering in app UI
- reward/settlement queue
- transport encryption and service discovery

## 5. 보안 기준

1. 재미 기능은 보안 threshold를 우회할 수 없다.
2. blind treasure match만으로 보상을 지급하지 않는다.
3. physical score, active challenge, hardware key, novelty, diversity가 함께 필요하다.
4. stationary node는 자동 보증자가 아니다.
5. PC Vault co-sign은 명시적 사용자 승인만 허용한다.
6. public rollout은 sensor calibration의 worst environment group이 기준을 통과한 뒤에만 가능하다.

## 6. 다음 구현 순서

1. Android BLE advertise와 rotating pseudonym 송신.
2. Apple CoreBluetooth foreground scan adapter.
3. Stationary HTTP status/receipt ingest endpoint.
4. Handheld to stationary local receipt relay.
5. Blind treasure epoch fetch/cache.
6. Game UI: daily hunt, bingo animation, badge, safety warning.
7. Local testnet: nullifier set, reward accounting, settlement queue.
