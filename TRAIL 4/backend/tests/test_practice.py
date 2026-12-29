from datetime import date

from app.content import LANGUAGES, PHRASES
from app.main import streak_length
from app.practice import build_exercise, compare_speech, words_of


def test_indian_vowel_signs_are_kept():
    assert words_of("आपका नाम क्या है?") == ["आपका", "नाम", "क्या", "है"]
    assert words_of("డాక్టర్\u200cని పిలవండి.") == ["డాక్టర్ని", "పిలవండి"]


def test_every_phrase_matches_itself():
    for code in LANGUAGES:
        for phrase in PHRASES[code].values():
            result = compare_speech(phrase["text"], phrase["text"])
            assert result["score"] == 100 and all(word["matched"] for word in result["words"])


def test_missing_and_extra_words():
    result = compare_speech("मुझे यह नहीं चाहिए", "मुझे यह चाहिए आज")
    assert [word["matched"] for word in result["words"]] == [True, True, False, True]
    assert result["extra_words"] == ["आज"]


def test_different_sentence_and_silence_fail():
    assert not compare_speech("நன்றி", "எனக்குப் பசிக்கிறது")["passed"]
    assert compare_speech("நன்றி", "")["score"] == 0


def test_word_breaks_do_not_count_as_mistakes():
    result = compare_speech("ನೀವು ಹೇಗಿದ್ದೀರಿ", "ನೀವುಹೇಗಿದ್ದೀರಿ")
    assert result["score"] == 100 and result["extra_words"] == []
    assert all(word["matched"] for word in result["words"])


def test_exercise_options_are_unique_and_include_the_answer():
    for question in build_exercise("ta-IN", "te-IN", "food", 5):
        ids = [option["id"] for option in question["options"]]
        assert len(set(ids)) == 4 and question["phrase"]["id"] in ids
        assert question["phrase"]["unit_id"] == "food"


def test_streak():
    days = {date(2026, 12, 27), date(2026, 12, 28)}
    assert streak_length(days, date(2026, 12, 29)) == 2
    assert streak_length(days | {date(2026, 12, 29)}, date(2026, 12, 29)) == 3
    assert streak_length(days, date(2026, 12, 31)) == 0
