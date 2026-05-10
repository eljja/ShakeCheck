# Desktop 앱 개발 계획

## 목적

Desktop 앱은 PC Vault와 stationary service node를 제공한다.

## 모드

### Personal Vault Mode

역할:

- 고액 결제 co-sign
- 새 기기 등록 승인
- 도난/피싱 시 freeze
- recovery delay
- spending policy 관리

### Stationary Service Mode

역할:

- receipt 검증
- batch relay
- watchtower
- optional local anchor
- service reward accounting

## 기술 후보

후보:

- Tauri: Rust core 공유에 유리, 가벼움
- Electron: 빠른 UI 개발, 무거움
- Native: Windows/macOS/Linux 각각 최적화, 비용 큼

현재 권장:

```text
Tauri + Rust core + platform keychain
```

단, Python prototype 단계에서는 CLI desktop vault부터 먼저 만든다.

## MVP 기능

1. Vault policy 설정
2. 모바일 기기 pairing
3. co-sign 요청 승인/거절
4. time lock
5. emergency freeze
6. recovery quorum flow
7. stationary node health monitor

