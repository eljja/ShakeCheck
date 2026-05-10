# iOS 앱 개발 계획

## 목적

iOS 앱은 privacy-safe wallet과 local witness 참여를 제공한다.

역할:

- CoreBluetooth 기반 nearby discovery
- Keychain/Secure Enclave key 보호
- receiver/sender/witness receipt 생성
- PC Vault 연동
- pending/final 상태 표시

## 기술 선택

권장:

- Swift
- SwiftUI
- CoreBluetooth
- CryptoKit + 추후 PQ bridge
- Keychain/Secure Enclave

## 핵심 제약

iOS는 background BLE와 scanning 제약이 강하다. 따라서 iOS 앱은 항상 자동 witness가 아니라, 다음 UX를 기본으로 둬야 한다.

```text
foreground active Shake
QR/NFC fallback
PC Vault assisted approval
pending settlement
```

## MVP 화면

1. Home
2. Pay/Receive
3. Witness Consent
4. Pending Receipts
5. Device Recovery
6. Vault Pairing

