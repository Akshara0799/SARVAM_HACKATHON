"""Compares what speech recognition heard with the sentence. No AI calls here."""

from difflib import SequenceMatcher

PASS_SCORE = 80


def words_of(text: str) -> list[str]:
    text = text.casefold().replace("’", "'").replace("'", "")
    return "".join(char if char.isalnum() else " " for char in text).split()


def compare_speech(target: str, transcript: str, seconds: float = 0) -> dict:
    """Line the two up in order, so a word in the wrong place or said once too often is noticed."""
    expected, heard = words_of(target), words_of(transcript)
    shown = target.split()
    if [words_of(word) for word in shown] != [[word] for word in expected]:
        shown = expected  # Punctuation or a hyphen changed the word count.
    blocks = SequenceMatcher(None, expected, heard, autojunk=False).get_matching_blocks()
    matched = {block.a + step for block in blocks for step in range(block.size)}
    used = {block.b + step for block in blocks for step in range(block.size)}
    score = round(200 * len(matched) / (len(expected) + len(heard))) if heard else 0
    return {
        "score": score,
        "passed": score >= PASS_SCORE,
        "words": [{"text": word, "matched": index in matched} for index, word in enumerate(shown)],
        "extra_words": [word for index, word in enumerate(heard) if index not in used],
        "transcript": transcript,
        "words_per_minute": round(len(heard) * 60 / seconds) if heard and seconds >= 1 else None,
    }
