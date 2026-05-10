# ShakeCheck Windows Mobile/Tablet App

This target is for Windows tablet, handheld, and convertible devices.

It is not a legacy Windows Phone OS target. Windows Phone is treated as a discontinued platform; the practical path is Windows App SDK, PWA, or a Tauri-based app that shares the desktop vault/service code.

Initial milestones:

1. Touch-first wallet and pending receipt UI.
2. QR/NFC/BLE adapter feasibility check.
3. Pairing with Desktop PC Vault mode.
4. Tablet witness consent flow.
5. Optional stationary service mode for always-on tablets.

The same SDK privacy rule applies: no raw GPS trace, raw RF identifiers, social graph, or stable global device id in public proof envelopes.

