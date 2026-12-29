from datetime import date

from app.content import LANGUAGES, PHRASE_IDS, PHRASES
from app.main import streak_length
from app.practice import build_questions, compare_speech, words_of


def test_indian_vowel_signs_are_kept():
    assert words_of("आपका नाम क्या है?") == ["आपका", "नाम", "क्या", "है"]
    assert words_of("డాక్టర్\u200cని పిలవండి.") == ["డాక్టర్ని", "పిలవండి"]


def test_every_phrase_matches_itself():
    for code in LANGUAGES:
        for phrase in PHRASES[code].values():
            result = compare_speech(phrase["text"], phrase["text"], code)
            assert result["score"] == 100 and all(word["matched"] for word in result["words"])


def test_missing_and_extra_words():
    result = compare_speech("मुझे यह नहीं चाहिए", "मुझे यह चाहिए आज", "hi-IN")
    assert [word["matched"] for word in result["words"]] == [True, True, False, True]
    assert result["extra_words"] == ["आज"]


def test_different_sentence_and_silence_fail():
    assert not compare_speech("நன்றி", "எனக்குப் பசிக்கிறது", "ta-IN")["passed"]
    assert compare_speech("நன்றி", "", "ta-IN")["score"] == 0


def test_word_breaks_do_not_count_as_mistakes():
    result = compare_speech("ನೀವು ಹೇಗಿದ್ದೀರಿ", "ನೀವುಹೇಗಿದ್ದೀರಿ", "kn-IN")
    assert result["score"] == 100 and result["extra_words"] == []
    assert all(word["matched"] for word in result["words"])


def test_spoken_numbers_written_as_digits_are_accepted():
    for code in LANGUAGES:
        assert compare_speech(PHRASES[code]["seven"]["text"], "7", code)["score"] == 100
        assert compare_speech(PHRASES[code]["ten"]["text"], "10.", code)["score"] == 100
    assert compare_speech("तीन", "३", "hi-IN")["score"] == 100
    assert not compare_speech("तीन", "4", "hi-IN")["passed"]


def test_no_question_has_two_right_options():
    for target in LANGUAGES:
        for base in LANGUAGES:
            if base == target:
                continue
            for question in build_questions(PHRASE_IDS, target, base, len(PHRASE_IDS), "mixed"):
                options = question["options"]
                assert question["phrase"] in options
                assert len({option["text"] for option in options}) == len({option["meaning"] for option in options}) == 4
                if question["mode"] == "build":
                    remaining = list(question["tiles"])
                    for word in question["phrase"]["text"].split():
                        remaining.remove(word)
                    assert len(remaining) == 2


def test_streak():
    days = {date(2026, 12, 27), date(2026, 12, 28)}
    assert streak_length(days, date(2026, 12, 29)) == 2
    assert streak_length(days | {date(2026, 12, 29)}, date(2026, 12, 29)) == 3
    assert streak_length(days, date(2026, 12, 31)) == 0
