# Android 앱 개발 계획

## 목적

Android 앱은 ShakeCheck의 첫 모바일 proof collector다.

역할:

- BLE/Wi-Fi/GNSS context summary 수집
- witness discovery
- sender/receiver/witness receipt 생성
- 소액 결제 UX
- 보물찾기형 mining quest
- 계정/기기 등록

## 기술 선택

권장:

- Kotlin
- Jetpack Compose
- Android Keystore
- Bluetooth LE
- Nearby 또는 QR/NFC fallback

초기 spike:

```text
BLE scan -> LocalContextSummary -> SDK receipt -> local verification
```

## 위험

- Android 제조사별 background 제한
- BLE MAC randomization
- 위치 권한 UX
- 배터리 사용량
- emulator/spoofing

## MVP 화면

1. Home: balance state, pending state
2. Nearby: 현재 Shake 가능성
3. Pay/Receive: QR + local proof
4. Witness: 동의 기반 witness 서명
5. Quest: 안전 cell 기반 mining challenge
6. Settings: privacy, device key, PC Vault 연결

