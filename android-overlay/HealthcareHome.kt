package com.pocketai.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp

/** Voice-first entry screen. Uses the existing guarded microphone and admin callbacks. */
@Composable
fun HealthcareHome(
    modifier: Modifier = Modifier,
    knowledgeCount: Int,
    recording: Boolean,
    busy: Boolean,
    onMicrophone: () -> Unit,
    onImport: () -> Unit,
    onTools: () -> Unit
) {
    Column(
        modifier.verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("YOUR HEALTH REFERENCE", color = PocketAccent, style = MaterialTheme.typography.labelSmall)
        Text("How can I help?", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.SemiBold)
        Text("Ask about symptoms, medicine information or a saved reference.", color = PocketMuted, style = MaterialTheme.typography.bodyMedium)

        Surface(shape = MaterialTheme.shapes.extraLarge, color = PocketSurface) {
            Column(
                Modifier.fillMaxWidth().background(Brush.verticalGradient(listOf(MaterialTheme.colorScheme.primaryContainer, PocketSurface))).padding(22.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text(when { recording -> "LISTENING"; busy -> "PROCESSING"; else -> "VOICE ASSISTANT" },
                    color = PocketAccent, style = MaterialTheme.typography.labelMedium)
                Box(Modifier.size(110.dp).background(MaterialTheme.colorScheme.surfaceVariant, CircleShape), contentAlignment = Alignment.Center) {
                    FilledIconButton(
                        onClick = onMicrophone,
                        enabled = !busy,
                        modifier = Modifier.size(88.dp),
                        colors = IconButtonDefaults.filledIconButtonColors(
                            containerColor = if (recording) MaterialTheme.colorScheme.error else PocketAccent,
                            contentColor = if (recording) MaterialTheme.colorScheme.onError else MaterialTheme.colorScheme.onPrimary
                        )
                    ) {
                        Icon(if (recording) Icons.Outlined.Stop else Icons.Outlined.Mic,
                            contentDescription = if (recording) "Finish recording" else "Start recording",
                            modifier = Modifier.size(38.dp))
                    }
                }
                Text(when { recording -> "Tap to finish"; busy -> "Working on your device…"; else -> "Tap to speak" },
                    style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Medium, textAlign = TextAlign.Center)
                Text("Review recognized words before sending. No cloud processing.", color = PocketMuted,
                    style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.Center)
            }
        }

        Surface(shape = MaterialTheme.shapes.medium, color = MaterialTheme.colorScheme.surfaceVariant) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("KNOWLEDGE LIBRARY", color = PocketAccent, style = MaterialTheme.typography.labelSmall)
                Text("$knowledgeCount saved passages", style = MaterialTheme.typography.titleLarge)
                Text(if (knowledgeCount == 0) "Import reviewed medical references to begin." else "Saved passages can be opened and checked in the library.",
                    color = PocketMuted, style = MaterialTheme.typography.bodySmall)
            }
        }
        HealthcareAction(Icons.Outlined.UploadFile, "Import references", "PDF, DOCX or TXT · administrator access", onImport)
        HealthcareAction(Icons.Outlined.Memory, "Offline tools", "Check local models, search and speech readiness", onTools)

        Text("Medical information only", color = MaterialTheme.colorScheme.secondary, style = MaterialTheme.typography.labelMedium)
        Text("Not a diagnosis or prescription. For urgent symptoms, seek immediate medical help. Check original sources with a qualified clinician.",
            color = PocketMuted, style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun HealthcareAction(icon: ImageVector, title: String, subtitle: String, onClick: () -> Unit) {
    Card(onClick = onClick, colors = CardDefaults.cardColors(containerColor = PocketSurface),
        modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(44.dp).background(MaterialTheme.colorScheme.primaryContainer, MaterialTheme.shapes.small), contentAlignment = Alignment.Center) {
                Icon(icon, null, tint = PocketAccent)
            }
            Column(Modifier.weight(1f)) {
                Text(title, style = MaterialTheme.typography.titleMedium)
                Text(subtitle, color = PocketMuted, style = MaterialTheme.typography.bodySmall)
            }
            Icon(Icons.Outlined.ArrowForward, null, modifier = Modifier.size(18.dp), tint = PocketMuted)
        }
    }
}
