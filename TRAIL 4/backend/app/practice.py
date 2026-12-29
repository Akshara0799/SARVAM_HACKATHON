"""Speaking comparison and exercise building. No AI calls here."""

import random
import unicodedata
from difflib import SequenceMatcher

from .content import PHRASE_IDS, UNITS, phrase_view

PASS_SCORE = 80
WORD_MATCH = 0.8


def words_of(text: str) -> list[str]:
    """Split into comparable words in any script.

    Letters, digits and combining marks are kept (vowel signs in Indian scripts are marks, so
    dropping them would change the words). Joiners are removed and other characters split words.
    """
    out = []
    for char in unicodedata.normalize("NFC", text).casefold():
        if char in "\u200c\u200d":
            continue
        out.append(char if unicodedata.category(char)[0] in "LMN" else " ")
    return "".join(out).split()


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def compare_speech(target: str, transcript: str) -> dict:
    expected, heard = words_of(target), words_of(transcript)
    # Longest in-order alignment of similar words, so repeated or reordered words are not
    # counted as matches just because they appear somewhere in the sentence.
    rows, cols = len(expected), len(heard)
    match = [[_similar(e, h) for h in heard] for e in expected]
    best = [[0.0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(rows - 1, -1, -1):
        for j in range(cols - 1, -1, -1):
            best[i][j] = max(best[i + 1][j], best[i][j + 1])
            if match[i][j] >= WORD_MATCH:
                best[i][j] = max(best[i][j], match[i][j] + best[i + 1][j + 1])
    matched, used, i, j = set(), set(), 0, 0
    while i < rows and j < cols:
        if match[i][j] >= WORD_MATCH and abs(best[i][j] - (match[i][j] + best[i + 1][j + 1])) < 1e-9:
            matched.add(i)
            used.add(j)
            i, j = i + 1, j + 1
        elif best[i + 1][j] >= best[i][j + 1]:
            i += 1
        else:
            j += 1

    joined_expected, joined_heard = "".join(expected), "".join(heard)
    if joined_expected and joined_expected == joined_heard:
        # Same speech, with word breaks written differently.
        matched, used = set(range(rows)), set(range(cols))
    score = round(_similar(joined_expected, joined_heard) * 100) if joined_heard else 0
    return {
        "score": score,
        "passed": score >= PASS_SCORE,
        "words": [{"text": word, "matched": index in matched} for index, word in enumerate(expected)],
        "extra_words": [word for index, word in enumerate(heard) if index not in used],
        "transcript": transcript,
    }


def build_exercise(target: str, base: str, unit_id: str | None, count: int) -> list[dict]:
    """Multiple-choice questions. Every option is a real phrase from the course."""
    pool = next((unit["phrases"] for unit in UNITS if unit["id"] == unit_id), PHRASE_IDS)
    questions = []
    for phrase_id in random.sample(pool, min(count, len(pool))):
        option_ids = random.sample([other for other in PHRASE_IDS if other != phrase_id], 3) + [phrase_id]
        random.shuffle(option_ids)
        questions.append({
            "phrase": phrase_view(phrase_id, target, base),
            "options": [phrase_view(option, target, base) for option in option_ids],
        })
    return questions
