# Healthcare UI 0.2 — source integration

The healthcare interface is a reproducible overlay of the pinned Pocket AI Android project rather than a web app. It keeps the original assistant, document extraction, RAG, storage, administrator checks and speech callbacks. Changes are isolated in the new repository; the upstream public repository is not modified.

## Changes
- Deep navy/teal Material 3 colors, larger typography hierarchy and rounded surfaces.
- Voice-first home with actual microphone callback, live recording/busy state, knowledge passage count and import/offline tool shortcuts.
- Four navigation destinations: Assistant, Library, Device (existing foreground voice session), Settings. Admin training remains PIN guarded.
- Medical information-only notice, custom pulse icon and separate debug application ID `com.pocketai.healthcare.debug`.
- No extra internet permission, fabricated health readings, clinical claims or external API.

## Build locally
Install JDK 17 or 21, Android SDK 35, Build Tools 35.0.0, NDK 27.2.12479018, CMake 3.22.1, Python 3 and Git. Set ANDROID_SDK_ROOT. From this repository:
```sh
bash scripts/checkout-upstream.sh
python3 scripts/apply-healthcare-ui.py --check
bash scripts/build-healthcare-debug.sh
```
Initial builds require network for dependencies and pinned model resources (approximately 900 MB of models). On a fresh checkout the build script applies the overlay, prepares dependencies, runs tests and lint and produces the debug APK. If dependency setup fails after the overlay, do not rerun the patch blindly; continue from the modified upstream directory using the original build steps. The script refuses dirty checkouts to protect user changes. No hosting is needed once installed. Use Android's local/offline TTS configuration.

Install the resulting APK on a supported phone using USB/ADB or a local file. Keep the original Pocket AI installed separately. Re-import reviewed reference files rather than publishing backups.

## Validation status
Pinned source anchors checked before committing. Android Compose compilation, lint, screenshot inspection, and actual phone tests remain pending; this is not an APK release. Original upstream UI tests may need label/navigation updates. BLE firmware and Android BLE client are not connected to the UI yet. Device tab is the existing foreground voice session only (not wake word or sensor dashboard).

## Acceptance
- First-run setup; PIN-gated imports; library source access; text and push-to-talk with review.
- Voice controls disabled while processing; no background activation change.
- Check small phone, keyboard open, large text, RTL scripts, screen rotation and TalkBack.
- Verify app ID, no INTERNET permission, offline mode, TTS readiness, heat and memory.
- Validate medical safety separately; do not use prototype output for diagnosis or prescriptions.
