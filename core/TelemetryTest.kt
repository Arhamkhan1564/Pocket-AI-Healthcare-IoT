package com.pocketai.healthcare.iot

fun main() {
    check(Telemetry.decode(byteArrayOf(1, 1, 0, 0)) == DeviceEvent(EventKind.HEARTBEAT, 0))
    check(Telemetry.decode(byteArrayOf(1, 2, 0x34, 0x12)) == DeviceEvent(EventKind.BUTTON_PRESS, 0x1234))
    check(Telemetry.decode(byteArrayOf(1, 1, -1, -1)) == DeviceEvent(EventKind.HEARTBEAT, 65535))
    check(Telemetry.decode(byteArrayOf(2, 1, 0, 0)) == null)
    check(Telemetry.decode(byteArrayOf(1, 99, 0, 0)) == null)
    check(Telemetry.decode(byteArrayOf(1, 1, 0)) == null)
    check(Telemetry.decode(byteArrayOf(1, 1, 0, 0, 0)) == null)
    check(Telemetry.decode(byteArrayOf()) == null)
    println("8 telemetry decoder checks passed")
}
