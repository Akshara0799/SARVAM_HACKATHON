"""Automatic checks on a finished dub."""

import re
import unicodedata
from difflib import SequenceMatcher


def normalise(text: str) -> str:
    """Keep letters, vowel signs and digits, so that punctuation doesn't count as an error."""
    text = unicodedata.normalize("NFC", text).lower()
    kept = "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in text)
    return re.sub(r"\s+", " ", kept).strip()


def speech_match(expected: str, heard: str) -> float:
    """How closely the transcribed dub matches its subtitles, from 0 to 1.

    A low score means the voice is unclear or words were lost. It does not
    judge whether the translation itself is right.
    """
    expected, heard = normalise(expected), normalise(heard)
    if not expected or not heard:
        return 0.0
    return SequenceMatcher(None, expected, heard, autojunk=False).ratio()
