# Blind Treasure Proof-of-Encounter Simulation

목적: 보물이 장소가 아니라 암호화된 기기/peer일 때, 사전 추적 없이 근접 link 순간에만 보물 여부를 판정하는 구조를 검증한다.

## 공개되는 값과 숨겨지는 값

- 공개: `epoch_id`, `epoch_salt`, `commitment`, reward rule
- 비공개: 실제 보물 기기 ID, 안정 MAC/기기 ID, 위치 이력, 사회적 연결
- 로컬 판정: `Hash(peer_pseudonym || epoch_salt) == commitment`

## 데모 결과

| finder | matched | reward | physical | reason |
|---|---:|---:|---:|---|
| finder-1 | False | 0.000 | 0.910 | commitment mismatch |
| finder-2 | True | 91.877 | 0.890 | blind treasure bingo |
| finder-3 | True | 55.502 | 0.680 | blind treasure bingo |

## 개발 방향 판정

이 방식은 GPS 좌표를 보물로 쓰지 않으므로 GPS spoofing의 직접 수익성을 낮춘다. 다만 BLE relay, 에뮬레이터, 다중 기기 농장은 여전히 가능하므로 실제 채굴 인정은 `commitment match`만이 아니라 active challenge, hardware-backed key, RF 다양성, 반복 조합 감쇠를 함께 통과해야 한다.
