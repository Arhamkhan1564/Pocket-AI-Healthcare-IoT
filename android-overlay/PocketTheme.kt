package com.pocketai.ui

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

val PocketAccent = Color(0xFF65DDD1)
val PocketMuted = Color(0xFFA9BECF)
val PocketSurface = Color(0xFF132639)

@Composable
fun PocketTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = PocketAccent, onPrimary = Color(0xFF003731),
            secondary = Color(0xFFB4C9FF), onSecondary = Color(0xFF142D59),
            background = Color(0xFF0A1725), onBackground = Color(0xFFE8F2FA),
            primaryContainer = Color(0xFF143D40), onPrimaryContainer = Color(0xFF9CF4EA),
            secondaryContainer = Color(0xFF253C60), onSecondaryContainer = Color(0xFFDAE5FF),
            surface = PocketSurface, onSurface = Color(0xFFE8F2FA),
            surfaceVariant = Color(0xFF20384C), onSurfaceVariant = Color(0xFFC0D2DF),
            outline = Color(0xFF6F899B), error = Color(0xFFFFB4AB)
        ),
        shapes = Shapes(
            extraSmall = RoundedCornerShape(8.dp), small = RoundedCornerShape(12.dp),
            medium = RoundedCornerShape(18.dp), large = RoundedCornerShape(24.dp),
            extraLarge = RoundedCornerShape(32.dp)
        ),
        content = content
    )
}
