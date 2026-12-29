import unicodedata

import pytest

from app.content import LANGUAGES, PHRASE_IDS, PHRASES, UNITS

BLOCKS = {"Devanagari": "DEVANAGARI", "Telugu": "TELUGU", "Tamil": "TAMIL", "Kannada": "KANNADA",
          "Malayalam": "MALAYALAM", "Bengali": "BENGALI", "Gujarati": "GUJARATI", "Gurmukhi": "GURMUKHI",
          "Odia": "ORIYA", "Latin": "LATIN"}


@pytest.mark.parametrize("code", LANGUAGES)
def test_every_language_has_the_whole_course_in_its_own_script(code):
    phrases = PHRASES[code]
    assert list(phrases) == PHRASE_IDS
    for unit in UNITS:
        assert len({phrases[phrase_id]["text"] for phrase_id in unit["phrases"]}) == len(unit["phrases"])
    block = BLOCKS[LANGUAGES[code]["script"]]
    for phrase in phrases.values():
        assert bool(phrase["romanization"]) == (code != "en-IN")
        for char in phrase["text"]:
            if char.isalpha():
                assert unicodedata.name(char).startswith(block), (phrase["text"], char)
