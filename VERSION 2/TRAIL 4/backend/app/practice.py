"""Speaking comparison and exercise building. No AI calls here."""

import random
import unicodedata
from difflib import SequenceMatcher

from .content import PHRASE_IDS, PHRASES, UNIT_BY_ID, UNIT_OF, phrase_view
from .vocabulary import WORD_IDS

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


def spell_numbers(words: list[str], language: str) -> list[str]:
    """Speech recognition may write a spoken number as a digit, in any script. Turn 1 to 10 back into words."""
    spelled = []
    for word in words:
        value = int(word) if word.isdecimal() else 0
        spelled += words_of(PHRASES[language][WORD_IDS["numbers"][value - 1]]["text"]) if 1 <= value <= 10 else [word]
    return spelled


def compare_speech(target: str, transcript: str, language: str) -> dict:
    expected = words_of(target)
    heard = spell_numbers(words_of(transcript), language)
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


def _wrong_options(answer: dict, target: str, base: str) -> list[dict]:
    """Three wrong options, from the same unit where possible so they are worth thinking about.

    Two entries can share a spelling or a meaning in some languages, so those are never offered together.
    """
    same_unit = [other for other in UNIT_BY_ID[answer["unit_id"]]["phrases"] if other != answer["id"]]
    others = [other for other in PHRASE_IDS if UNIT_OF[other] != answer["unit_id"]]
    chosen = [answer]
    for phrase_id in random.sample(same_unit, len(same_unit)) + random.sample(others, len(others)):
        option = phrase_view(phrase_id, target, base)
        if all(option["text"] != seen["text"] and option["meaning"] != seen["meaning"] for seen in chosen):
            chosen.append(option)
        if len(chosen) == 4:
            break
    return chosen[1:]


def _tiles(answer: dict, target: str) -> list[str] | None:
    """The words of a phrase in random order with two extra words, or None if it is too short to build."""
    words = answer["text"].split()
    if not 3 <= len(words) <= 7:
        return None
    extras = {word for other in PHRASE_IDS for word in PHRASES[target][other]["text"].split()} - set(words)
    tiles = words + random.sample(sorted(extras), 2)
    random.shuffle(tiles)
    return tiles


def build_questions(phrase_ids: list[str], target: str, base: str, count: int, mode: str) -> list[dict]:
    """Questions about the given items.

    Modes: "listen" (hear it, choose the meaning), "recall" (see the meaning, choose how to say it),
    "recognise" (read it, choose the meaning), "build" (put the words in order), and "mixed" for a test.
    """
    questions = []
    for index, phrase_id in enumerate(random.sample(phrase_ids, min(count, len(phrase_ids)))):
        answer = phrase_view(phrase_id, target, base)
        tiles = _tiles(answer, target) if mode == "mixed" and index % 3 == 2 else None
        asked = ("build" if tiles else ("recall", "recognise")[index % 2]) if mode == "mixed" else mode
        options = _wrong_options(answer, target, base) + [answer]
        random.shuffle(options)
        questions.append({"mode": asked, "phrase": answer, "options": options, "tiles": tiles})
    return questions
