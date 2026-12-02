#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -d upstream ]]; then bash scripts/checkout-upstream.sh; fi
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
if [[ -z "$sdk" || ! -d "$sdk/ndk/27.2.12479018" || ! -d "$sdk/platforms/android-35" ]]; then
  echo "Set ANDROID_SDK_ROOT to an SDK with Android 35 and NDK 27.2.12479018. Install Build Tools 35.0.0 and CMake 3.22.1 too." >&2
  exit 1
fi
python3 scripts/apply-healthcare-ui.py
cd upstream
python3 scripts/fetch-offline-models.py
python3 scripts/prepare-onnxruntime-android.py --ndk "$sdk/ndk/27.2.12479018"
export ANDROID_HOME="$sdk"
./gradlew --init-script ../scripts/robolectric-ci.gradle testDebugUnitTest lintDebug assembleDebug
echo "APK: upstream/app/build/outputs/apk/debug/app-debug.apk (debug signing only)"
