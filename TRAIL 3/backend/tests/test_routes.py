import json
import pytest

from app.ai import AIUpstreamError
from app.main import app


class MockAI:
    async def chat(self, messages):
        prompt = messages[-1]["content"].lower() if messages else ""
        return json.dumps({
            "title": "Mocked Roadmap",
            "modules": [{
                "title": "Mock Module",
                "description": "Mock description",
                "lessons": [{
                    "title": "Mock Lesson",
                    "summary": "Mock summary",
                    "estimated_minutes": 20,
                }],
            }],
        }) if "roadmap" in prompt else "Mock lesson or tutor response"


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "service": "accentverse-api"}


def test_core_onboarding_roadmap_lesson_complete_progress(client, monkeypatch):
    monkeypatch.setattr("app.main.get_ai_client", lambda: MockAI())

    onboard = client.post("/onboarding", json={
        "name": "Asha",
        "target_role": "Frontend Developer",
        "daily_minutes": 30,
        "language": "en-IN",
        "experience_level": "beginner",
    })
    assert onboard.status_code == 201
    user_id = onboard.json()["id"]

    roadmap = client.post("/roadmap", json={
        "user_id": user_id,
        "goal_title": "Frontend Developer",
    })
    assert roadmap.status_code == 201
    assert roadmap.json()["title"] == "Mocked Roadmap"
    assert roadmap.headers["X-AI-Mode"] == "fallback"
    lesson_id = roadmap.json()["modules"][0]["lessons"][0]["id"]

    lesson = client.get(f"/lessons/{lesson_id}")
    assert lesson.status_code == 200
    assert lesson.json()["content"] == "Mock lesson or tutor response"

    complete = client.post(f"/lessons/{lesson_id}/complete", json={"user_id": user_id})
    assert complete.json()["completed"] is True
    progress = client.get(f"/progress/{user_id}")
    assert progress.json()["completed_lessons"] == 1


def test_fallback_is_labeled_and_quiz_flow(client):
    onboard = client.post("/onboarding", json={
        "name": "Dev",
        "target_role": "Python",
        "daily_minutes": 20,
    }).json()

    roadmap = client.post("/roadmap", json={
        "user_id": onboard["id"],
        "goal_title": "Build a small project",
        "focus": "Python",
    })
    assert roadmap.headers["X-AI-Mode"] == "fallback"
    assert roadmap.json()["title"].startswith("[Development fallback] Build a small project")
    assert roadmap.json()["modules"][0]["lessons"][0]["title"] == "Introduction to Python"

    quiz = client.post("/quiz/generate", json={"topic": "Python", "question_count": 2})
    assert quiz.status_code == 201
    assert quiz.headers["X-AI-Mode"] == "fallback"
    assert quiz.json()["title"].startswith("[Development fallback]")

    evaluation = client.post("/quiz/evaluate", json={
        "quiz_id": quiz.json()["quiz_id"],
        "user_id": onboard["id"],
        "answers": [0, 0],
    })
    assert evaluation.status_code == 200
    assert evaluation.json()["passed"] is True
    progress = client.get(f"/progress/{onboard['id']}")
    assert progress.json()["average_quiz_score"] == 100.0


def test_tutor_chat_and_history(client, monkeypatch):
    monkeypatch.setattr("app.main.get_ai_client", lambda: MockAI())
    chat = client.post("/tutor/chat", json={"message": "Explain arrays"})
    assert chat.status_code == 200
    conversation_id = chat.json()["conversation_id"]
    assert chat.json()["role"] == "assistant"

    history = client.get(f"/tutor/conversations/{conversation_id}")
    assert history.status_code == 200
    assert len(history.json()["messages"]) == 2


def test_speech_routes_return_503_without_key(client):
    transcription = client.post(
        "/speech/transcribe",
        files={"file": ("audio.wav", b"RIFF", "audio/wav")},
    )
    assert transcription.status_code == 503

    synthesis = client.post("/speech/synthesize", json={"text": "Hello"})
    assert synthesis.status_code == 503


def test_transcription_route_forwards_audio_and_language(client, monkeypatch):
    from app import config

    class SpeechAI:
        async def transcribe(self, audio, filename, language_code):
            assert audio == b"synthetic audio"
            assert filename == "question.webm"
            assert language_code == "ta-IN"
            return {"transcript": "வணக்கம்", "language_code": "ta-IN"}

    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")
    monkeypatch.setattr("app.main.get_ai_client", lambda: SpeechAI())
    response = client.post(
        "/speech/transcribe",
        data={"language_code": "ta-IN"},
        files={"file": ("question.webm", b"synthetic audio", "audio/webm")},
    )

    assert response.status_code == 200
    assert response.json() == {"transcript": "வணக்கம்", "language_code": "ta-IN"}


def test_synthesis_route_uses_language_persona_and_returns_model(client, monkeypatch):
    from app import config

    class SpeechAI:
        async def synthesize(self, text, language_code, speaker, model, pace):
            assert language_code == "ta-IN"
            assert speaker == "aravind_ta_ads"
            assert model == "bulbul:v4-flash"
            return "d2F2"

    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")
    monkeypatch.setattr("app.main.get_ai_client", lambda: SpeechAI())
    response = client.post("/speech/synthesize", json={
        "text": "வணக்கம்",
        "language_code": "ta-IN",
    })

    assert response.status_code == 200
    assert response.json() == {
        "audio_base64": "d2F2",
        "mime_type": "audio/wav",
        "model": "bulbul:v4-flash",
        "speaker": "aravind_ta_ads",
    }


@pytest.mark.parametrize("route", [
    ("roadmap", "/roadmap", {"user_id": 1}),
])
def test_upstream_errors_are_surfaceable(client, monkeypatch, route):
    name, path, payload = route
    from app import config
    client.post("/onboarding", json={
        "name": "API",
        "target_role": "Backend",
        "daily_minutes": 30,
    })

    class ErrorAI:
        async def chat(self, messages):
            raise AIUpstreamError(429, {"error": {"message": "quota exceeded"}})

    monkeypatch.setattr("app.main.get_ai_client", lambda: ErrorAI())
    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")

    response = client.post(path, json={"user_id": 1, "goal_title": "Backend"})
    assert response.status_code == 429
