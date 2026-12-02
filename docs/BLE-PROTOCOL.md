# BLE event protocol v1 — bench only

Transport: BLE GATT notifications, ESP32 peripheral, Android central.
Service UUID: 9f4a0001-7c38-4b3e-9f51-8cdbb240a101
Event characteristic UUID: 9f4a0002-7c38-4b3e-9f51-8cdbb240a101
Characteristic: notify only, standard CCCD. No commands or patient data.

Exactly four bytes:
| Offset | Field | Encoding |
| --- | --- | --- |
| 0 | Version | 0x01 |
| 1 | Type | 0x01 heartbeat; 0x02 button press |
| 2 | Sequence low | unsigned |
| 3 | Sequence high | unsigned |

Sequence increments modulo 65536; it resets on ESP32 reboot. Receiver must not treat it as authentication or a persistent device identity. Unknown versions/types and malformed lengths are rejected. No timestamp or sensor readings in v1. Heartbeat approximately once per second when subscribed; button is an active-low GPIO19 with 40 ms debounce. Notifications are not guaranteed delivery. Connection state and heartbeat timeout must be handled by the Android integration.

Example: hex 01 02 34 12 means button press, sequence 4660.

Security: intentionally bench-only; no authentication in this version. Do not use it to start microphone recording, transfer health information, or control treatment. Production integration requires pairing, explicit user authorization and device identity checks.
