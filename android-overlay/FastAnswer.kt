package com.pocketai.data

import java.text.Normalizer
import java.util.Locale

/** Exact owner-approved aliases; no guessed intent, dose or changed number. */
object FastAnswer {
    fun key(text: String): String = Normalizer.normalize(text, Normalizer.Form.NFC)
        .lowercase(Locale.ROOT).trim().trimEnd('?', '!', '.', '؟', '۔').trim()
        .replace(Regex("\\s+"), " ")

    fun aliases(text: String): Set<String> = text.split('\n', '|').map(::key).filter(String::isNotBlank).toSet()

    fun matches(question: String, variants: String): Boolean =
        key(question).let { it.isNotEmpty() && it in aliases(variants) }

    // Explicit Q/A blocks are preferable to a loosely relevant paragraph.
    private val qa = Regex("(?im)^\\s*Q(?:uestion)?\\s*:\\s*([^\\r\\n]+?)\\s+A(?:nswer)?\\s*:\\s*([^\\r\\n]+)")

    fun documentAnswers(question: String, text: String): List<String> {
        val explicit = qa.findAll(text).filter { matches(question, it.groupValues[1]) }
            .map { it.groupValues[2].trim() }.filter { it.isNotBlank() }.distinct().toList()
        if (explicit.isNotEmpty()) return explicit
        // Conservative extractive definition lookup. Do not pretend an arbitrary
        // keyword match answers questions about dose, dates, negatives, or comparisons.
        val q = key(question)
        val subject = when {
            q.startsWith("what is ") -> q.removePrefix("what is ")
            q.startsWith("what are ") -> q.removePrefix("what are ")
            else -> return emptyList()
        }.trim()
        if (subject.length < 2 || subject.contains(Regex("\\b(?:not|without|except|dose|dosage|side effects|contraindications|versus|vs)\\b"))) return emptyList()
        val definition = Regex("^" + Regex.escape(subject) + "\\s+(?:is|are|means|refers to)\\s+.+", RegexOption.IGNORE_CASE)
        return text.split(Regex("(?<=[.!?۔])\\s+|\\r?\\n"))
            .map(String::trim)
            .filter { it.length in 12..400 && definition.matches(it) }
            .distinct()
    }
}
