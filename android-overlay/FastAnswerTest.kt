package com.pocketai.data

import org.junit.Assert.*
import org.junit.Test

class FastAnswerTest {
    @Test fun aliasesNormalizeOnlyCaseWhitespaceAndEndPunctuation() {
        assertTrue(FastAnswer.matches("AOA!", "AOA\nAssalamualaikum | السلام علیکم"))
        assertTrue(FastAnswer.matches("السلام علیکم", "AOA\nالسلام علیکم"))
        assertFalse(FastAnswer.matches("not AOA", "AOA"))
        assertFalse(FastAnswer.matches("dose 10.5", "dose 105"))
    }
    @Test fun explicitQuestionAndAnswer() {
        assertEquals(listOf("Wa Alaikum Assalam"), FastAnswer.documentAnswers("AOA", "Q: AOA | Assalamualaikum\nA: Wa Alaikum Assalam"))
        assertTrue(FastAnswer.documentAnswers("What is diabetes?", "Q: AOA\nA: Wa Alaikum Assalam").isEmpty())
    }
    @Test fun exactDefinitionOnly() {
        assertEquals(listOf("RAM is temporary memory."), FastAnswer.documentAnswers("What is RAM?", "RAM is temporary memory. ROM is different."))
        assertTrue(FastAnswer.documentAnswers("What is RAM dosage?", "RAM is temporary memory.").isEmpty())
    }
}
