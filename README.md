# Pocket AI – Healthcare IoT

Offline voice-controlled healthcare information appliance built around a repurposed Android smartphone motherboard and an ESP32 peripheral.

**Status: early engineering prototype (milestone 0.2, UI source preview).** This is not a medical device, diagnostic system or prescribing tool. No real patient records or unreviewed clinical advice should be stored in this public repository.

## Architecture
- Android: reuse the original [Pocket AI](https://github.com/Arhamkhan1564/Pocket-ai) app (document ingestion, local retrieval, speech and TTS), adapting it into a separate healthcare edition.
- ESP32: local BLE transport, physical controls and eventually experimental sensors.
- Internet is unnecessary during operation; initial dependency/model setup may require it.
- Medical safety: source-based information, confirmation of critical words, abstention on insufficient evidence and referral for urgent symptoms. Prototype sensors never drive medical recommendations.

## What exists in this repository today
- Healthcare Android UI overlay: voice-first home, navy/teal theme, separate device tab, protected administrator flow. See [Android UI and build](docs/ANDROID-UI.md).
- Version 1 BLE event protocol and Kotlin decoder with eight executable host checks.
- ESP32 Arduino peripheral starter for heartbeat and debounced button events; not hardware-tested.
- Pinned upstream checkout script, architecture and development roadmap.
- No compiled healthcare Android APK, clinical dataset, wake word or validated sensor readings yet.

## Android APK build
Use `bash scripts/build-healthcare-debug.sh` on a configured Android SDK workstation; see [build requirements](docs/ANDROID-UI.md). No server is needed to operate the installed app.

## Quick start
1. Run `bash scripts/checkout-upstream.sh` to obtain the pinned Pocket AI baseline locally. Follow its documented build prerequisites.
2. Run `bash scripts/test-core.sh` with JDK and Kotlin CLI installed.
3. Open `firmware/pocket_peripheral/pocket_peripheral.ino` in Arduino IDE with the ESP32 Arduino core. Start with a standard ESP32 DevKit, GPIO19 button to GND, and USB power. Compile and verify BLE notifications with a test client.
4. Read [protocol](docs/BLE-PROTOCOL.md) and [roadmap](docs/ROADMAP.md) before integrating the Android transport.

## Privacy and scope
This repository is public. Never commit patient data, private documents, model credentials, signing keys or device identifiers. BLE v1 is a bench-only unauthenticated protocol: it carries non-sensitive events only, not patient data, microphone activation or clinical information. A secure pairing and authorization design is required before product deployment.
