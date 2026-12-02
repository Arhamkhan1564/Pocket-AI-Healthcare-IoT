#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
kotlinc core/Telemetry.kt core/TelemetryTest.kt -include-runtime -d "$tmp/test.jar"
java -jar "$tmp/test.jar"
