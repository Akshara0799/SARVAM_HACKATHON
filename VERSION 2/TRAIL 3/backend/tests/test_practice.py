from app.practice import compare_speech


def missed(result):
    return [word["text"] for word in result["words"] if not word["matched"]]


def test_same_sentence_scores_full_marks_whatever_the_punctuation():
    result = compare_speech("Let’s explain it, please.", "lets explain it please", 2)
    assert result["score"] == 100 and result["passed"]
    assert result["words_per_minute"] == 120
    assert [word["text"] for word in result["words"]] == ["Let’s", "explain", "it,", "please."]


def test_missing_repeated_and_reordered_words_are_noticed():
    assert missed(compare_speech("the cat and the dog", "the cat and dog")) == ["the"]
    assert compare_speech("a cat", "a a cat")["extra_words"] == ["a"]
    assert not compare_speech("one two three", "three two one")["passed"]


def test_silence_scores_zero():
    result = compare_speech("Hello there", "", 5)
    assert result["score"] == 0 and result["words_per_minute"] is None
