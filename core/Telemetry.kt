package com.pocketai.healthcare.iot

enum class EventKind(val wire: Int) { HEARTBEAT(1), BUTTON_PRESS(2) }
data class DeviceEvent(val kind: EventKind, val sequence: Int)

object Telemetry {
    const val SIZE = 4
    const val VERSION = 1
    fun decode(bytes: ByteArray): DeviceEvent? {
        if (bytes.size != SIZE || (bytes[0].toInt() and 255) != VERSION) return null
        val kind = EventKind.values().firstOrNull { it.wire == (bytes[1].toInt() and 255) } ?: return null
        val sequence = (bytes[2].toInt() and 255) or ((bytes[3].toInt() and 255) shl 8)
        return DeviceEvent(kind, sequence)
    }
}
