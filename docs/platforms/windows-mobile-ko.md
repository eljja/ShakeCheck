# Windows 모바일/태블릿 앱 개발 계획

## 범위

이 타깃은 과거 `Windows Phone OS`가 아니라 Windows 태블릿, 휴대형 Windows 기기, 2-in-1 PC를 대상으로 한다.

현실적 선택지:

- Windows App SDK
- PWA
- Tauri 기반 touch-first 앱

현재 권장:

```text
Desktop 앱과 codebase를 공유하는 Tauri/Windows App SDK 계열
```

## 역할

- 터치 기반 wallet
- QR/NFC/BLE 가능성 실험
- PC Vault pairing
- witness consent
- pending receipt 확인
- stationary service mode 옵션

## 주의

Windows Phone OS 자체를 별도 네이티브 대상으로 삼는 것은 권장하지 않는다. 생태계와 배포 채널이 사실상 유지되지 않기 때문이다.

따라서 ShakeCheck에서 말하는 Windows 모바일은 다음 의미로 고정한다.

```text
Windows mobile/tablet = Windows tablet/handheld/2-in-1 app target
Windows Phone OS != primary target
```

