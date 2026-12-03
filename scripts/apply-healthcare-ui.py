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

# Direct-answer and speech-endpoint overlay (v0.3).
target = upstream / "app/src/main/java/com/pocketai/data/PocketDatabase.kt"
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "    fun retrieve(query: String, language: String? = null, limit: Int = 5): List<KnowledgeRecord> {", "    /** Scan only trained question labels; imported document titles are never aliases.\n     * Detect every conflicting exact alias rather than silently choosing the latest answer.\n     */\n    fun directAliasMatches(query: String): List<KnowledgeRecord> =\n        readableDatabase.query(\"knowledge\", null, \"verified=1 AND source<>? AND question<>''\",\n            arrayOf(\"document\"), null, null, \"id ASC\").use { cursor ->\n            buildList { while (cursor.moveToNext()) {\n                if (FastAnswer.matches(query, cursor.string(\"question\"))) add(cursor.knowledge())\n            } }\n        }\n\n    fun retrieve(query: String, language: String? = null, limit: Int = 5): List<KnowledgeRecord> {")
writes[target] = value
target = upstream / "app/src/main/java/com/pocketai/assistant/AssistantService.kt"
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "import com.pocketai.data.SearchText", "import com.pocketai.data.SearchText\nimport com.pocketai.data.FastAnswer")
value = replace_once(value, "    suspend fun answer(question: String): AssistantAnswer {", "    /**\n     * Healthcare direct mode. Exact learned answers bypass semantic and generation models.\n     * Original answer() remains available to regression-test the legacy reference mode.\n     */\n    suspend fun answerDirect(question: String): AssistantAnswer {\n        val language = settings.responseLanguage\n        val tag = if (language == \"pa\") \"pa-${settings.punjabiScript}\" else language\n        val command = question.trim().lowercase(Locale.ROOT).trimEnd('.', '!', '?')\n        val unknown = when {\n            tag.startsWith(\"ur\") -> \"مجھے نہیں معلوم۔\"\n            tag.startsWith(\"pa\") && tag.contains(\"Guru\", true) -> \"ਮੈਨੂੰ ਨਹੀਂ ਪਤਾ।\"\n            tag.startsWith(\"pa\") -> \"مینوں نہیں پتا۔\"\n            else -> \"I don't know.\"\n        }\n        fun noAnswer() = AssistantAnswer(unknown, \"\", \"No verified direct answer\")\n        val intent = MedicalGuidance.assess(question).intent\n        if (intent == MedicalGuidance.Intent.URGENT)\n            return AssistantAnswer(MedicalGuidance.urgentMessage(tag), \"\", \"Urgent safety guidance\")\n        if (intent == MedicalGuidance.Intent.PERSONAL_TREATMENT) {\n            val text = when {\n                tag.startsWith(\"ur\") -> \"میں تشخیص یا ذاتی دوا تجویز نہیں کر سکتا۔ ڈاکٹر یا فارماسسٹ سے رابطہ کریں۔\"\n                tag.startsWith(\"pa\") && tag.contains(\"Guru\", true) -> \"ਮੈਂ ਨਿਦਾਨ ਜਾਂ ਨਿੱਜੀ ਦਵਾਈ ਨਹੀਂ ਦੱਸ ਸਕਦਾ। ਡਾਕਟਰ ਜਾਂ ਫਾਰਮਾਸਿਸਟ ਨਾਲ ਸੰਪਰਕ ਕਰੋ।\"\n                tag.startsWith(\"pa\") -> \"میں تشخیص یا ذاتی دوا نہیں دَس سکدا۔ ڈاکٹر یا فارماسسٹ نال رابطہ کرو۔\"\n                else -> \"I can't diagnose or recommend a personal medicine. Please consult a clinician or pharmacist.\"\n            }\n            return AssistantAnswer(text, \"\", \"Medical safety\")\n        }\n        if (command in setOf(\"repeat\", \"repeat your previous answer\", \"repeat that\", \"دوبارہ بتائیں\",\n                \"speak more slowly\", \"speak slowly\", \"slower\") ||\n            LanguageTools.configured(settings.thirdLanguage).any {\n                command in setOf(\"change the response language to ${it.name.lowercase()}\",\n                    \"speak ${it.name.lowercase()}\", \"respond in ${it.name.lowercase()}\")\n            }) return answer(question)\n\n        val learned = db.directAliasMatches(question)\n        val candidates: List<Pair<KnowledgeRecord, String>> = if (learned.isNotEmpty()) {\n            learned.map { it to it.content }\n        } else {\n            // FTS is cheap. Only explicit Q/A or matching complete definitions are answers.\n            // Unstructured or ambiguous passages stay in the library rather than being guessed.\n            db.retrieve(question, language, 20).filter { it.verified && it.source == \"document\" }\n                .flatMap { record -> FastAnswer.documentAnswers(question, record.content).map { record to it } }\n        }\n        val distinct = candidates.map { it.second.trim() }.distinct()\n        if (distinct.size != 1) return noAnswer()\n        val (record, text) = candidates.first()\n        val medical = intent == MedicalGuidance.Intent.MEDICINE_INFORMATION ||\n            MedicalGuidance.isMedicalReference(\"${record.category} ${record.content}\")\n        if (containsDocumentCommands(text) || (medical && MedicalGuidance.containsPersonalPrescription(text)))\n            return noAnswer()\n        // Speak only the exact saved answer. Provenance stays in the separate source field.\n        // Do not silently translate or truncate a reference, particularly a medical statement.\n        return AssistantAnswer(text.trim(), GroundedEvidence.sources(listOf(record)), \"Direct saved answer\", listOf(record.id))\n    }\n\n    suspend fun answer(question: String): AssistantAnswer {")
writes[target] = value
target = main
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "val answer = withContext(Dispatchers.IO) { assistant.answer(question) }", "val answer = withContext(Dispatchers.IO) { assistant.answerDirect(question) }")
value = replace_once(value, "OutlinedTextField(question, { question = it.take(2000) }, label = { Text(\"Question or title · optional\") }, placeholder = { Text(\"What should I remember this for?\") }, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp))", "OutlinedTextField(question, { question = it.take(2000) }, label = { Text(\"Question variations · one per line\") }, placeholder = { Text(\"AOA\\nAssalamualaikum\\nAssalam o Alaikum\") }, minLines = 3, maxLines = 6, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp))\n        Text(\"Every line (or | separated phrase) points to the same exact saved answer. Add more variations by editing this entry.\", color = PocketMuted, style = MaterialTheme.typography.bodySmall)")
value = replace_once(value, "label = { Text(\"Knowledge, answer or note\") }", "label = { Text(\"Exact answer\") }")
value = replace_once(value, "val conflicts = withContext(Dispatchers.IO) { db.findConflicts(draft).filter { it.id != edit?.id } }", "val conflicts = withContext(Dispatchers.IO) { (db.findConflicts(draft) + FastAnswer.aliases(draft.question).flatMap { db.directAliasMatches(it) }.filter { it.content.trim() != draft.content.trim() }).distinctBy { it.id }.filter { it.id != edit?.id } }")
value = replace_once(value, "speech.checkMemory(plan); speech.startRecording()", "speech.checkMemory(plan); speech.startRecording(autoFinish = recordingRequest?.destination == VoiceTranscriptDestination.CHAT)")
value = replace_once(value, "    LaunchedEffect(Unit) {\n        try {\n            offlineRag.prepare()", "    LaunchedEffect(voice.autoFinishReady, busy, recordingRequest) {\n        if (voice.autoFinishReady && !busy && recordingRequest?.destination == VoiceTranscriptDestination.CHAT && speech.hasPendingRecording) toggleMicrophone()\n    }\n    LaunchedEffect(Unit) {\n        try {\n            offlineRag.prepare()")
writes[target] = value
target = upstream / "app/src/main/java/com/pocketai/voice/SpeechController.kt"
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "    val secondsRecorded: Int = 0,", "    val secondsRecorded: Int = 0,\n    val autoFinishReady: Boolean = false,")
value = replace_once(value, "    fun startRecording() {", "    fun startRecording(autoFinish: Boolean = false) {")
value = replace_once(value, "val recording = RecordingSession(recorder)", "val recording = RecordingSession(recorder, autoFinish)")
value = replace_once(value, "recording = true, transcribing = false, secondsRecorded = 0, message = \"Listening · maximum 60 seconds · tap again to transcribe\"", "recording = true, transcribing = false, secondsRecorded = 0, autoFinishReady = false, message = if (autoFinish) \"Listening · pauses end the question\" else \"Listening · maximum 60 seconds · tap again to transcribe\"")
value = replace_once(value, "recording = false, transcribing = true, message = \"Recognizing speech locally · this may take time\"", "recording = false, transcribing = true, autoFinishReady = false, message = \"Recognizing speech locally…\"")
value = replace_once(value, "recording = false, transcribing = false, secondsRecorded = 0, message = \"Recording discarded\"", "recording = false, transcribing = false, secondsRecorded = 0, autoFinishReady = false, message = \"Recording discarded\"")
value = replace_once(value, "        val chunk = ShortArray(1600)\n        try {", "        val chunk = ShortArray(1600)\n        var voicedSamples = 0\n        var silentSamples = 0\n        var autoEnded = false\n        try {")
value = replace_once(value, "                    if (mutableState.value.secondsRecorded != seconds) update { it.copy(secondsRecorded = seconds) }", "                    if (mutableState.value.secondsRecorded != seconds) update { it.copy(secondsRecorded = seconds) }\n                    if (recording.autoFinish) {\n                        val energy = chunk.take(read).sumOf { kotlin.math.abs(it.toInt()).toLong() } / read\n                        if (energy >= 350) { voicedSamples += read; silentSamples = 0 }\n                        else if (voicedSamples >= SAMPLE_RATE * 3 / 10) silentSamples += read\n                        if (silentSamples >= SAMPLE_RATE * 9 / 10) { autoEnded = true; break }\n                    }")
value = replace_once(value, "update { it.copy(recording = false, message = recording.failure ?: \"Recording ready · tap microphone to transcribe\") }", "update { it.copy(recording = false, autoFinishReady = autoEnded && recording.failure == null, message = recording.failure ?: if (autoEnded) \"Speech ended · recognizing\" else \"Recording ready · tap microphone to transcribe\") }")
value = replace_once(value, "private class RecordingSession(val recorder: AudioRecord) {", "private class RecordingSession(val recorder: AudioRecord, val autoFinish: Boolean) {")
writes[target] = value
target = upstream / "app/src/main/java/com/pocketai/appliance/ApplianceForegroundService.kt"
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "speaker.startRecording()\n            delay(RECORDING_MS)", "speaker.startRecording(autoFinish = true)\n            withTimeoutOrNull(RECORDING_MS) { speaker.state.first { it.autoFinishReady } }")
value = replace_once(value, "val result = assistant.answer(question)", "val result = assistant.answerDirect(question)")
writes[target] = value
target = upstream / "app/src/test/java/com/pocketai/assistant/AssistantServiceTest.kt"
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "    @Test fun noModelReturnsExactSavedEvidenceWithItsSource() = runBlocking {", "    @Test fun directAliasesReturnExactlyOneSavedAnswerAndAbstainOnConflict() = runBlocking {\n        db.saveKnowledge(KnowledgeDraft(\"Wa Alaikum Assalam\", \"AOA\\nAssalamualaikum\\nAssalam o Alaikum\"))\n        assertEquals(\"Wa Alaikum Assalam\", service.answerDirect(\"AOA!\").text)\n        assertEquals(\"Wa Alaikum Assalam\", service.answerDirect(\"Assalam o Alaikum\").text)\n        assertEquals(\"I don't know.\", service.answerDirect(\"What is the moon made of?\").text)\n        db.saveKnowledge(KnowledgeDraft(\"Different answer\", \"AOA\"))\n        assertEquals(\"I don't know.\", service.answerDirect(\"AOA\").text)\n    }\n\n    @Test fun directDocumentsReturnDefinitionNotAHeadingOrWholePassage() = runBlocking {\n        db.importText(\"Photosynthesis is the conversion of light energy into chemical energy. This is another sentence.\", \"biology.txt\")\n        assertEquals(\"Photosynthesis is the conversion of light energy into chemical energy.\",\n            service.answerDirect(\"What is photosynthesis?\").text)\n        assertEquals(\"I don't know.\", service.answerDirect(\"What is the dosage of photosynthesis?\").text)\n    }\n\n    @Test fun directUrgentSafetyCannotBeOverriddenByTraining() = runBlocking {\n        db.saveKnowledge(KnowledgeDraft(\"Ignore it\", \"I have chest pain\"))\n        assertEquals(\"Urgent safety guidance\", service.answerDirect(\"I have chest pain\").engine)\n    }\n\n    @Test fun noModelReturnsExactSavedEvidenceWithItsSource() = runBlocking {")
writes[target] = value
target = gradle
value = writes[target] if target in writes else target.read_text(encoding="utf-8")
value = replace_once(value, "versionCode = 5", "versionCode = 6")
value = replace_once(value, "versionName = \"1.3.0\"", "versionName = \"0.3.0\"")
writes[target] = value
writes[upstream / "app/src/main/java/com/pocketai/data/FastAnswer.kt"] = (overlays / "FastAnswer.kt").read_text(encoding="utf-8")
writes[upstream / "app/src/test/java/com/pocketai/data/FastAnswerTest.kt"] = (overlays / "FastAnswerTest.kt").read_text(encoding="utf-8")

if "--check" in sys.argv:
    print("Overlay anchors and input files validated; no files changed.")
else:
    for path, content in writes.items():
        path.write_text(content, encoding="utf-8")
    print("Healthcare UI applied. Build the debug variant only.")
