import pytest

from app.ai import AIUpstreamError
from app.main import app


class MockAI:
    def __init__(self):
        self.requests = []
        self.replies = []

    async def chat(self, messages):
        self.requests.append(messages)
        return "Mock lesson or tutor response"

    async def chat_json(self, messages, name, schema):
        self.requests.append(messages)
        if self.replies:
            return self.replies.pop(0)
        if name == "quiz":
            return {"title": "Mock quiz", "questions": [
                {"question": f"Question {n}", "options": ["Right", "B", "C", "D"], "answer_index": 0, "explanation": "Why"}
                for n in range(3)]}
        return {"title": "Mocked Roadmap", "modules": [{"title": "Mock Module", "description": "Mock description", "lessons": [
            {"title": "Mock Lesson", "summary": "Mock summary", "estimated_minutes": 20}]}]}


@pytest.fixture()
def live(monkeypatch):
    from app import config
    ai = MockAI()
    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")
    monkeypatch.setattr("app.main.get_ai_client", lambda: ai)
    return ai


@pytest.fixture()
def learner(client):
    return client.post("/onboarding", json={
        "name": "Asha", "target_role": "Python", "language": "ta-IN", "experience_level": "intermediate"}).json()["id"]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "service": "skillsprint-ai"}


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
        "answers": [question["answer_index"] for question in quiz.json()["questions"]],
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
        async def chat_json(self, messages, name, schema):
            raise AIUpstreamError(429, {"error": {"message": "quota exceeded"}})

    monkeypatch.setattr("app.main.get_ai_client", lambda: ErrorAI())
    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")

    response = client.post(path, json={"user_id": 1, "goal_title": "Backend"})
    assert response.status_code == 429


def test_content_uses_the_learners_language_and_level(client, live, learner):
    roadmap = client.post("/roadmap", json={"user_id": learner}).json()
    lesson_id = roadmap["modules"][0]["lessons"][0]["id"]
    client.get(f"/lessons/{lesson_id}")
    client.post("/quiz/generate", json={"lesson_id": lesson_id, "user_id": learner})
    assert len(live.requests) == 3
    for messages in live.requests:
        text = " ".join(message["content"] for message in messages)
        assert "Tamil" in text and "intermediate" in text
    # The quiz is written from the lesson the learner read.
    assert "Mock lesson or tutor response" in live.requests[-1][-1]["content"]


def test_unusable_ai_content_is_tried_once_more(client, live, learner):
    live.replies = [{}]
    assert client.post("/roadmap", json={"user_id": learner}).status_code == 201
    live.replies = [{"modules": []}, {"modules": [{"title": "Empty", "lessons": []}]}]
    assert client.post("/roadmap", json={"user_id": learner}).status_code == 502


def test_questions_that_cannot_be_answered_are_dropped():
    from app.learning import clean_questions
    good = {"question": "Q", "options": ["a", "b", "c"], "answer_index": 2, "explanation": "x"}
    bad = [{**good, "answer_index": 7}, {**good, "options": ["a", "a"]}, {**good, "question": ""}, "text", {}]
    [kept] = clean_questions({"questions": [*bad, good]}, 5)
    assert kept["options"][kept["answer_index"]] == "c"


def test_tutor_instructions_stay_out_of_the_saved_chat(client, live, learner):
    body = {"message": "What is a loop?", "user_id": learner, "language": "ta-IN", "level": "advanced"}
    chat = client.post("/tutor/chat", json=body).json()
    system, question = live.requests[-1]
    assert system["role"] == "system" and "Tamil" in system["content"] and "advanced" in system["content"]
    assert question["content"] == "What is a loop?"
    saved = client.get(f"/tutor/conversations/{chat['conversation_id']}").json()["messages"]
    assert saved[0]["content"] == "What is a loop?"
    other = client.post("/tutor/chat", json={**body, "user_id": None, "conversation_id": chat["conversation_id"]})
    assert other.status_code == 404


def test_long_chats_send_recent_messages_starting_with_the_learner(client, live, learner):
    chat_id = None
    for _ in range(13):
        chat_id = client.post("/tutor/chat", json={
            "message": "Next", "user_id": learner, "conversation_id": chat_id}).json()["conversation_id"]
    roles = [message["role"] for message in live.requests[-1]]
    assert roles[:2] == ["system", "user"] and roles[-1] == "user" and len(roles) <= 21


def test_mastery_and_review_follow_quiz_answers(client, live, learner):
    roadmap = client.post("/roadmap", json={"user_id": learner}).json()
    lesson_id = roadmap["modules"][0]["lessons"][0]["id"]
    assert client.get(f"/progress/{learner}").json()["mastery"][0]["percent"] is None
    assert client.post("/quiz/review", json={"user_id": learner}).status_code == 404

    def answer(quiz, right):
        chosen = [q["answer_index"] if n < right else (q["answer_index"] + 1) % 4 for n, q in enumerate(quiz["questions"])]
        client.post("/quiz/evaluate", json={"quiz_id": quiz["quiz_id"], "user_id": learner, "answers": chosen})
        return client.get(f"/progress/{learner}").json()

    progress = answer(client.post("/quiz/generate", json={"lesson_id": lesson_id, "user_id": learner}).json(), right=1)
    assert (progress["missed_questions"], progress["mastery"][0]["percent"]) == (2, 33)

    review = client.post("/quiz/review", json={"user_id": learner}).json()
    assert [q["question"] for q in review["questions"]] == ["Question 1", "Question 2"]
    progress = answer(review, right=2)
    assert (progress["missed_questions"], progress["mastery"][0]["percent"]) == (0, 100)


def test_development_lessons_are_not_kept(client, learner):
    roadmap = client.post("/roadmap", json={"user_id": learner}).json()
    lesson_id = roadmap["modules"][0]["lessons"][0]["id"]
    assert "Development mode" in client.get(f"/lessons/{lesson_id}").json()["content"]
    assert client.get("/roadmap/1").json()["modules"][0]["lessons"][0]["content"] is None
