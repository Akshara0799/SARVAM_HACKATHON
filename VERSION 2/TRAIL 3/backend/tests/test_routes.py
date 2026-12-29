from datetime import date, timedelta

import pytest

from app import config
from app.ai import AIUpstreamError
from app.main import streak_length
from app.models import PracticeActivity, utcnow


class PartnerAI:
    def __init__(self):
        self.requests = []

    async def chat_json(self, messages, name, schema):
        self.requests.append(messages)
        return {"text": "Which city?", "suggestions": ["Pune.", "Delhi."],
                "correction": {"needed": True, "corrected": "I live in Pune.", "explanation": "Use live."}}


@pytest.fixture()
def user_id(client):
    return client.post("/onboarding", json={
        "name": "Asha", "target_role": "Interviews", "language": "ta-IN", "experience_level": "intermediate",
    }).json()["id"]


@pytest.fixture()
def live(monkeypatch):
    ai = PartnerAI()
    monkeypatch.setattr(config.settings, "sarvam_api_key", "configured")
    monkeypatch.setattr("app.main.get_ai_client", lambda: ai)
    return ai


def start(client, user_id, scenario="casual"):
    return client.post("/conversation/start", json={"user_id": user_id, "scenario": scenario}).json()


def test_partner_remembers_the_conversation(client, user_id, live):
    chat = start(client, user_id)
    for text in ("I am live in Pune", "It is big"):
        response = client.post("/conversation/message", json={"conversation_id": chat["conversation_id"], "message": text})
        assert response.status_code == 200
    assert response.json()["reply"]["correction"]["corrected"] == "I live in Pune."
    sent = live.requests[-1]
    assert [item["role"] for item in sent] == ["system", "user", "assistant", "user", "assistant", "user"]
    assert "I am live in Pune" in [item["content"] for item in sent]
    assert "Tamil" in sent[0]["content"] and "intermediate" in sent[0]["content"]


def test_failed_reply_is_not_saved(client, user_id, live, monkeypatch):
    chat = start(client, user_id)

    async def fail(*args):
        raise AIUpstreamError(429, {"error": {"message": "quota exceeded"}})

    monkeypatch.setattr(live, "chat_json", fail)
    response = client.post("/conversation/message", json={"conversation_id": chat["conversation_id"], "message": "Hi"})
    assert response.status_code == 429
    assert client.get(f"/progress/{user_id}").json()["counts"]["conversation"] == 0


def test_demo_mode_is_labelled(client, user_id):
    chat = start(client, user_id, "interview")
    assert chat["demo"] is True
    reply = client.post("/conversation/message", json={"conversation_id": chat["conversation_id"], "message": "Hi"}).json()
    assert reply["demo"] is True and reply["reply"]["text"]


def test_progress_starts_empty_and_counts_real_practice(client, user_id):
    empty = client.get(f"/progress/{user_id}").json()
    assert (empty["streak"], empty["words"], empty["speaking_seconds"], empty["recent"]) == (0, 0, 0, [])

    client.post("/pronunciation/analyze", json={
        "user_id": user_id, "target": "Good morning", "transcript": "good morning", "ref": "s1", "seconds": 2.2})
    client.post("/listening/complete", json={"user_id": user_id, "exercise_id": "airport", "correct": 1, "total": 2})
    client.post("/pronunciation/analyze", json={"user_id": user_id, "target": "Hello", "transcript": ""})
    data = client.get(f"/progress/{user_id}").json()
    assert data["counts"] == {"conversation": 0, "speaking": 1, "listening": 1}
    assert data["average_scores"] == {"speaking": 100, "listening": 50}
    assert (data["words"], data["speaking_seconds"], data["streak"], data["today_count"]) == (2, 2, 1, 2)
    assert data["recent"][0]["ref"] == "airport"


def test_days_follow_the_learners_time_zone(client, user_id, db_session_factory):
    db = db_session_factory()
    db.add(PracticeActivity(user_id=user_id, kind="listening", created_at=utcnow().replace(hour=20, minute=0) - timedelta(days=1)))
    db.commit()
    week = client.get(f"/progress/{user_id}?utc_offset_minutes=330").json()["week"]
    # 20:00 UTC is already the next day in India.
    counted = [day["date"] for day in week if day["count"]]
    assert counted == [utcnow().date().isoformat()]


def test_streak():
    today = date(2026, 12, 29)
    days = {today - timedelta(days=back) for back in (1, 2, 4)}
    assert streak_length(days, today) == 2
    assert streak_length(days | {today}, today) == 3


def test_speech_needs_a_key(client):
    files = {"file": ("speech.webm", b"RIFF", "audio/webm")}
    assert client.post("/speech/transcribe", files=files).status_code == 503
    assert client.post("/speech/synthesize", json={"text": "Hello"}).status_code == 503


@pytest.mark.parametrize("path, body", [
    ("/conversation/start", {"user_id": 99, "scenario": "casual"}),
    ("/conversation/message", {"conversation_id": 99, "message": "Hi"}),
    ("/listening/complete", {"user_id": 99, "exercise_id": "x", "correct": 1, "total": 1}),
])
def test_unknown_records(client, path, body):
    assert client.post(path, json=body).status_code == 404
