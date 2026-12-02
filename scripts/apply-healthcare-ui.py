#!/usr/bin/env python3
"""Apply the reviewed healthcare UI overlay to the pinned, clean upstream checkout."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
upstream = root / "upstream"
revision = "e21043de47adc07d26e7bcf5fc85a7f6524e780a"
def git(*args):
    return subprocess.check_output(["git", "-C", str(upstream), *args], text=True).strip()

if not upstream.is_dir() or git("rev-parse", "HEAD") != revision:
    sys.exit("Run scripts/checkout-upstream.sh first. The overlay requires the pinned revision.")
if git("status", "--porcelain"):
    sys.exit("Upstream checkout is not clean. Refusing to overwrite existing changes.")

def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Expected one matching source anchor: " + old[:100])
    return source.replace(old, new, 1)

ui = Path("app/src/main/java/com/pocketai/ui")
main = upstream / ui / "PocketApp.kt"
source = main.read_text(encoding="utf-8")
start = "        if (conversations.isEmpty()) {\n            BoxWithConstraints(Modifier.weight(1f).fillMaxWidth()) {"
end = "        } else LazyColumn(Modifier.weight(1f).fillMaxWidth(), state = listState,"
if source.count(start) != 1 or source.count(end) != 1:
    sys.exit("Unexpected chat layout; refusing to patch.")
a = source.index(start)
b = source.index(end, a)
source = source[:a] + "        if (conversations.isEmpty()) {\n            HealthcareHome(\n                modifier = Modifier.weight(1f).fillMaxWidth(),\n                knowledgeCount = knowledgeCount,\n                recording = recording,\n                busy = busy,\n                onMicrophone = onMicrophone,\n                onImport = onTeach,\n                onTools = onModels\n            )\n" + source[b:]
replacements = [
    ("Text(\"pocket ai\", fontSize = 22.sp", "Text(\"Pocket AI\", fontSize = 22.sp"),
    ("Text(\"YOUR KNOWLEDGE. YOUR DEVICE.\", fontSize = 8.sp", "Text(\"HEALTHCARE EDITION\", fontSize = 10.sp"),
    ("label = { Text(\"Training Mode\") }", "label = { Text(\"Admin · Training\") }"),
    ("NavigationBarItem(selected = page in setOf(\"settings\", \"languages\", \"audio\", \"models\", \"diagnostics\", \"backup\", \"security\", \"history\", \"appliance\"), onClick = { page = \"settings\" }, icon = { Icon(Icons.Outlined.Tune, null) }, label = { Text(\"Resources\") })", "NavigationBarItem(selected = page == \"appliance\", onClick = { page = \"appliance\" }, icon = { Icon(Icons.Outlined.Mic, null) }, label = { Text(\"Device\") })\n                    NavigationBarItem(selected = page in setOf(\"settings\", \"languages\", \"audio\", \"models\", \"diagnostics\", \"backup\", \"security\", \"history\"), onClick = { page = \"settings\" }, icon = { Icon(Icons.Outlined.Tune, null) }, label = { Text(\"Settings\") })"),
    ("else \"Ask Pocket AI…\"", "else \"Ask a health question…\""),
    ("Text(\"Private by design\", color = PocketMuted", "Text(\"On-device\", color = PocketMuted"),
    ("Text(\"  pocket ai\", fontWeight = FontWeight.Bold", "Text(\"  Pocket AI\", fontWeight = FontWeight.Bold"),
    ("\"Your personal, offline knowledge companion. Built for the phone you already have.\"", "\"Your offline healthcare information assistant, powered by the phone you already have. Not a diagnostic or prescribing tool.\""),
]
for old, new in replacements:
    source = replace_once(source, old, new)
gradle = upstream / "app/build.gradle.kts"
gradle_text = replace_once(gradle.read_text(encoding="utf-8"), 'applicationId = "com.pocketai"', 'applicationId = "com.pocketai.healthcare"')
manifest = upstream / "app/src/main/AndroidManifest.xml"
manifest_text = replace_once(manifest.read_text(encoding="utf-8"), 'android:label="Pocket AI"', 'android:label="Pocket AI Healthcare"')
# Validate all inputs before writing any changes.
overlays = root / "android-overlay"
writes = {
    main: source,
    gradle: gradle_text,
    manifest: manifest_text,
    upstream / ui / "PocketTheme.kt": (overlays / "PocketTheme.kt").read_text(encoding="utf-8"),
    upstream / ui / "HealthcareHome.kt": (overlays / "HealthcareHome.kt").read_text(encoding="utf-8"),
    upstream / "app/src/main/res/drawable/ic_launcher.xml": (overlays / "ic_launcher.xml").read_text(encoding="utf-8"),
}
if "--check" in sys.argv:
    print("Overlay anchors and input files validated; no files changed.")
else:
    for path, content in writes.items():
        path.write_text(content, encoding="utf-8")
    print("Healthcare UI applied. Build the debug variant only.")
