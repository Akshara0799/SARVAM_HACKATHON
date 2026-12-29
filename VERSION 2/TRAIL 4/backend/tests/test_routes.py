import pytest

from app import config
from app.ai import AIUpstreamError
from app.content import PHRASES

LEARNER = {"name": "Asha", "base_language": "en-IN", "target_language": "te-IN", "level": "beginner",
           "goal": "Talk to my grandparents", "daily_goal": 2}
REPLY = {"text": "మీకు ఏమి కావాలి?", "romanization": "meeku emi kaavaali?", "meaning": "What would you like?",
         "correction": {"needed": True, "corrected": "నాకు టీ కావాలి.", "explanation": "Use naaku for 'I want'."},
         "suggestions": [{"text": "ఒక టీ ఇవ్వండి.", "romanization": "oka tea ivvandi", "meaning": "One tea, please."}]}


@pytest.fixture()
def learner(client):
    response = client.post("/learners", json=LEARNER)
    assert response.status_code == 201
    return response.json()


def use_ai(monkeypatch, ai):
    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")
    monkeypatch.setattr("app.main.get_ai_client", lambda: ai)


def test_languages_and_course(client):
    assert len(client.get("/languages").json()) == 11
    units = client.get("/course", params={"target": "ta-IN", "base": "hi-IN"}).json()["units"]
    assert len(units) == 13
    assert units[0]["phrases"][0] == {"id": "hello", "unit_id": "greetings", "text": "வணக்கம்.",
                                      "romanization": "vanakkam", "meaning": "नमस्ते।"}
    assert client.get("/course", params={"target": "xx-IN", "base": "hi-IN"}).status_code == 422


def test_learner_can_switch_language_but_not_to_their_own(client, learner):
    path = f"/learners/{learner['id']}"
    assert client.put(path, json={**LEARNER, "target_language": "bn-IN"}).json()["target_language"] == "bn-IN"
    assert client.put(path, json={**LEARNER, "target_language": "en-IN"}).status_code == 422
    assert client.get(path).json()["target_language"] == "bn-IN"


def test_demo_conversation_is_labelled_and_in_the_target_language(client, learner):
    started = client.post("/conversation/start", json={"learner_id": learner["id"], "scenario": "market"}).json()
    assert started["demo"] is True
    reply = client.post("/conversation/message", json={"chat_id": started["chat_id"], "message": "నమస్కారం"}).json()
    assert reply["demo"] is True
    assert reply["reply"]["text"] in {phrase["text"] for phrase in PHRASES["te-IN"].values()}


def test_live_conversation_sends_language_and_history(client, learner, monkeypatch):
    seen = []

    class AI:
        async def chat_json(self, messages, name, schema):
            seen.append(messages)
            return REPLY

    use_ai(monkeypatch, AI())
    chat_id = client.post("/conversation/start",
                          json={"learner_id": learner["id"], "scenario": "restaurant"}).json()["chat_id"]
    first = client.post("/conversation/message", json={"chat_id": chat_id, "message": "నాకు టీ"}).json()
    assert first["demo"] is False
    assert first["reply"]["correction"]["corrected"] == "నాకు టీ కావాలి."
    client.post("/conversation/message", json={"chat_id": chat_id, "message": "ధన్యవాదాలు"})
    assert "Telugu" in seen[0][0]["content"] and "English" in seen[0][0]["content"]
    assert [message["role"] for message in seen[1]] == ["system", "user", "assistant", "user", "assistant", "user"]
    assert seen[1][3]["content"] == "నాకు టీ" and seen[1][-1]["content"] == "ధన్యవాదాలు"


def test_long_conversation_keeps_roles_alternating(client, learner, monkeypatch):
    seen = []

    class AI:
        async def chat_json(self, messages, name, schema):
            seen.append([message["role"] for message in messages])
            return REPLY

    use_ai(monkeypatch, AI())
    chat_id = client.post("/conversation/start",
                          json={"learner_id": learner["id"], "scenario": "everyday"}).json()["chat_id"]
    for turn in range(12):
        client.post("/conversation/message", json={"chat_id": chat_id, "message": str(turn)})
    for roles in seen:
        assert roles[0] == "system" and all(a != b for a, b in zip(roles, roles[1:]))


def test_failed_message_is_not_saved_and_error_is_shown(client, learner, monkeypatch):
    class AI:
        async def chat_json(self, messages, name, schema):
            raise AIUpstreamError(429, {"error": {"message": "quota exceeded"}})

    use_ai(monkeypatch, AI())
    chat_id = client.post("/conversation/start",
                          json={"learner_id": learner["id"], "scenario": "everyday"}).json()["chat_id"]
    response = client.post("/conversation/message", json={"chat_id": chat_id, "message": "hi"})
    assert response.status_code == 429 and response.json()["detail"]["message"] == "quota exceeded"
    assert client.get(f"/progress/{learner['id']}").json()["counts"]["conversation"] == 0


def test_switching_language_ends_the_old_conversation(client, learner):
    chat_id = client.post("/conversation/start",
                          json={"learner_id": learner["id"], "scenario": "everyday"}).json()["chat_id"]
    client.put(f"/learners/{learner['id']}", json={**LEARNER, "target_language": "ta-IN"})
    assert client.post("/conversation/message", json={"chat_id": chat_id, "message": "hi"}).status_code == 409


def test_custom_lesson(client, learner, monkeypatch):
    assert client.post("/lessons/custom", json={"learner_id": learner["id"], "topic": "cricket"}).status_code == 503

    class AI:
        async def chat_json(self, messages, name, schema):
            assert messages[-1]["content"] == "Topic: cricket"
            return {"title": "Cricket", "phrases": [REPLY, {"text": ""}, "junk"]}

    use_ai(monkeypatch, AI())
    lesson = client.post("/lessons/custom", json={"learner_id": learner["id"], "topic": "cricket"}).json()
    assert [phrase["text"] for phrase in lesson["phrases"]] == [REPLY["text"]]


def test_progress_is_built_from_real_practice(client, learner):
    learner_id = learner["id"]
    empty = client.get(f"/progress/{learner_id}").json()
    assert empty["streak"] == 0 and empty["recent"] == [] and empty["average_scores"]["test"] is None

    client.post("/lessons/complete", json={"learner_id": learner_id, "unit_id": "greetings"})
    spoken = client.post("/speaking/check", json={
        "learner_id": learner_id, "target": "ధన్యవాదాలు.", "transcript": "ధన్యవాదాలు", "phrase_id": "thank_you"}).json()
    assert spoken["passed"] is True
    result = client.post("/exercises/complete", json={"learner_id": learner_id, "kind": "quiz", "answers": [
        {"phrase_id": "hello", "chosen_id": "hello"}, {"phrase_id": "thank_you", "chosen_id": "hello"}]}).json()
    assert result == {"correct": 1, "total": 2, "score": 50, "passed": False}

    data = client.get(f"/progress/{learner_id}").json()
    assert data["today_count"] == 3 and data["streak"] == 1
    assert data["counts"]["quiz"] == 1
    assert data["average_scores"] == {"speaking": 100, "listening": None, "test": None}
    assert data["week"][-1]["count"] == 3

    client.put(f"/learners/{learner_id}", json={**LEARNER, "target_language": "ta-IN"})
    other = client.get(f"/progress/{learner_id}").json()
    assert other["counts"]["quiz"] == 0 and other["streak"] == 1


def test_silence_is_not_recorded_as_practice(client, learner):
    client.post("/speaking/check", json={"learner_id": learner["id"], "target": "ధన్యవాదాలు", "transcript": " "})
    assert client.get(f"/progress/{learner['id']}").json()["counts"]["speaking"] == 0


def test_speech_needs_a_key(client):
    audio = {"file": ("speech.webm", b"audio", "audio/webm")}
    assert client.post("/speech/transcribe", files=audio, data={"language_code": "te-IN"}).status_code == 503
    assert client.post("/speech/synthesize", json={"text": "నమస్కారం", "language_code": "te-IN"}).status_code == 503


def test_speech_uses_the_language_being_learned(client, monkeypatch):
    class AI:
        async def transcribe(self, audio, filename, language_code):
            assert (audio, filename, language_code) == (b"audio", "speech.webm", "ta-IN")
            return {"transcript": "வணக்கம்", "language_code": "ta-IN"}

        async def synthesize(self, text, language_code, pace):
            assert (text, language_code, pace) == ("வணக்கம்", "ta-IN", 0.7)
            return "d2F2"

    use_ai(monkeypatch, AI())
    heard = client.post("/speech/transcribe", files={"file": ("speech.webm", b"audio", "audio/webm")},
                        data={"language_code": "ta-IN"})
    assert heard.json()["transcript"] == "வணக்கம்"
    spoken = client.post("/speech/synthesize", json={"text": "வணக்கம்", "language_code": "ta-IN", "pace": 0.7})
    assert spoken.json() == {"audio_base64": "d2F2", "mime_type": "audio/wav"}


def test_code_opens_the_same_learner_on_another_device(client):
    learner = client.post("/learners", json={
        "name": "Asha", "base_language": "en-IN", "target_language": "te-IN"}).json()
    code = client.post(f"/learners/{learner['id']}/code").json()["code"]
    assert len(code) == 14
    assert client.post(f"/learners/{learner['id']}/code").json()["code"] == code
    assert client.post("/learners/open", json={"code": f" {code.lower().replace('-', ' ')} "}).json() == learner
    assert client.post("/learners/open", json={"code": "AAAA-BBBB-CCCC"}).status_code == 404
    assert client.post("/learners/99/code").status_code == 404
