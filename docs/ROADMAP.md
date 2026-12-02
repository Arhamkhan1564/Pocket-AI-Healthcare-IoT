# Engineering roadmap

## M0 – Foundation (current)
- [x] Define architecture and pinned upstream revision.
- [x] Define non-medical BLE event packet.
- [x] Add portable Kotlin decoder and executable host checks.
- [x] Add ESP32 bench firmware draft.
- [ ] Compile firmware and verify on hardware.

## M1 – Android baseline
- [ ] Checkout pinned original Pocket AI; verify dependency/model licenses and build reproducibility.
- [ ] Select donor phone; record Android/API level, RAM, free storage, supported ABIs, thermal behavior, audio and BLE.
- [ ] Establish separate app ID and private signing key. Do not reuse unavailable original signing key.
- [ ] Produce a debug APK with offline document import and push-to-talk verified in airplane mode.
- [ ] Profile memory; initially prioritize English and cited excerpts over generation.

## M2 – Healthcare safety and knowledge
- [ ] Review existing MedicalGuidance rules and multilingual false negatives (including negation).
- [ ] Build reviewed source manifest with provenance, version, content permissions and review dates.
- [ ] Require user confirmation of critical medical terms and numbers; abstain on uncertain transcripts.
- [ ] Never prescribe, diagnose or infer personalized dosage; provide source-backed general information and appropriate escalation.
- [ ] Protect local sensitive data, disable unnecessary history, validate privacy and backups.
- [ ] Obtain qualified healthcare review; test with synthetic cases only until appropriate validation.

## M3 – IoT integration
- [ ] Implement Android BLE client with API-level permissions, lifecycle, reconnection and error handling.
- [ ] Validate peripheral identity and secure pairing before any sensitive data or control.
- [ ] Verify heartbeat and button event in app. Button must not silently enable microphone.
- [ ] Add RGB indicator and explicit user-controlled activation.
- [ ] Integrate experimental temperature and pulse sensors separately, label limitations and reject stale/invalid readings.
- [ ] Use sensors only for demonstration, never diagnosis or dose selection.

## M4 – Appliance mode
- [ ] Test push-to-talk and screen-off foreground service on donor phone.
- [ ] Explore wake word with Android microphone restrictions, visible consent, mute and clear recording indicator.
- [ ] Verify long-running reliability, heat, power consumption and restart behavior. Do not assume auto-start is supported.

## M5 – Physical assembly
- [ ] Keep donor phone intact until software acceptance.
- [ ] Identify original battery, charging board, display dependencies, microphone, speaker and flex cables.
- [ ] Use compatible protected power and intact battery; avoid direct battery rail modification.
- [ ] Prototype enclosure, cooling, audio openings, accessible charging and service port.
- [ ] Run end-to-end offline, disconnect, safety, thermal and privacy tests.
