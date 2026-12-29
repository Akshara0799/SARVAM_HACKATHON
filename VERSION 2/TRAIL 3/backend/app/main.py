from collections import Counter
from datetime import date, timedelta, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import AIUpstreamError, get_ai_client
from .config import settings
from .database import Base, engine, get_db
from .models import Conversation, Message, PracticeActivity, User, utcnow
from .partner import REPLY_SCHEMA, SCENARIOS, clean_reply, demo_reply, opening_reply, partner_prompt
from .practice import compare_speech, words_of
from .schemas import (
    ConversationMessageRequest, ConversationStartRequest, LanguageCode, ListeningResultRequest,
    OnboardingRequest, PronunciationRequest, SpeechSynthesisRequest, UserResponse,
)

HISTORY_MESSAGES = 16
MAX_AUDIO_BYTES = 10 * 1024 * 1024

Db = Annotated[Session, Depends(get_db)]

app = FastAPI(title="AccentVerse API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)


def ai_error(error: AIUpstreamError) -> HTTPException:
    detail = error.detail
    if isinstance(detail, dict):
        detail = detail.get("error", detail)
    return HTTPException(status_code=error.status_code, detail=detail)


def find_user(user_id: int, db: Session) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Learner not found")
    return user


@app.get("/health")
def health():
    return {"status": "ok", "service": "accentverse-api", "live": settings.live}


# ---- Learners ----

@app.post("/onboarding", response_model=UserResponse, status_code=201)
def onboarding(payload: OnboardingRequest, db: Db):
    user = User(**payload.model_dump())
    db.add(user)
    db.commit()
    return UserResponse.model_validate(user, from_attributes=True)


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Db):
    return UserResponse.model_validate(find_user(user_id, db), from_attributes=True)


# ---- Conversation partner ----

@app.get("/scenarios")
def scenarios():
    return [{"id": key, "title": value["title"]} for key, value in SCENARIOS.items()]


@app.post("/conversation/start", status_code=201)
def start_conversation(payload: ConversationStartRequest, db: Db):
    user = find_user(payload.user_id, db)
    if payload.scenario not in SCENARIOS:
        raise HTTPException(404, "Situation not found")
    reply = opening_reply(payload.scenario)
    chat = Conversation(user_id=user.id, title=payload.scenario)
    chat.messages.append(Message(role="assistant", content=reply["text"]))
    db.add(chat)
    db.commit()
    return {"conversation_id": chat.id, "reply": reply, "demo": not settings.live}


@app.post("/conversation/message")
async def conversation_message(payload: ConversationMessageRequest, db: Db):
    chat = db.get(Conversation, payload.conversation_id)
    if not chat or chat.title not in SCENARIOS:
        raise HTTPException(404, "Conversation not found. Start a new one.")
    user = find_user(chat.user_id, db)
    if settings.live:
        # The partner speaks first, so a stage note keeps user and assistant messages alternating.
        messages = [{"role": "system", "content": partner_prompt(user, chat.title)},
                    {"role": "user", "content": "(The scene begins.)"}]
        recent = chat.messages[-HISTORY_MESSAGES:]
        if recent and recent[0].role == "user":
            recent = recent[1:]
        messages += [{"role": item.role, "content": item.content} for item in recent]
        messages.append({"role": "user", "content": payload.message})
        try:
            data = await get_ai_client().chat_json(messages, "partner_reply", REPLY_SCHEMA)
        except AIUpstreamError as exc:
            raise ai_error(exc)
        reply = clean_reply(data)
        if not reply:
            raise HTTPException(502, "The AI sent an empty reply. Please try again.")
    else:
        reply = demo_reply(sum(item.role == "user" for item in chat.messages))

    # Saved only after a reply exists, so a failed message can simply be sent again.
    chat.messages.append(Message(role="user", content=payload.message))
    chat.messages.append(Message(role="assistant", content=reply["text"]))
    db.add(PracticeActivity(user_id=user.id, kind="conversation", ref=chat.title,
                            words=len(words_of(payload.message)), seconds=round(payload.seconds)))
    db.commit()
    return {"reply": reply, "demo": not settings.live}


# ---- Speaking and listening ----

@app.post("/pronunciation/analyze")
def analyze_pronunciation(payload: PronunciationRequest, db: Db):
    user = find_user(payload.user_id, db)
    result = compare_speech(payload.target, payload.transcript, payload.seconds)
    if payload.transcript.strip():
        db.add(PracticeActivity(user_id=user.id, kind="speaking", ref=payload.ref, score=result["score"],
                                words=len(words_of(payload.transcript)), seconds=round(payload.seconds)))
        db.commit()
    return result


@app.post("/listening/complete")
def complete_listening(payload: ListeningResultRequest, db: Db):
    user = find_user(payload.user_id, db)
    if payload.correct > payload.total:
        raise HTTPException(400, "There cannot be more correct answers than questions")
    score = round(100 * payload.correct / payload.total)
    db.add(PracticeActivity(user_id=user.id, kind="listening", ref=payload.exercise_id, score=score))
    db.commit()
    return {"score": score}


@app.post("/speech/transcribe")
async def transcribe_audio(language_code: Annotated[LanguageCode, Form()] = "en-IN", file: UploadFile = File(...)):
    audio = await file.read(MAX_AUDIO_BYTES + 1)
    if not audio:
        raise HTTPException(400, "The recording is empty")
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(413, "The recording is too long. Keep it under 30 seconds.")
    try:
        return await get_ai_client().transcribe(audio, file.filename or "speech.webm", language_code)
    except AIUpstreamError as exc:
        raise ai_error(exc)


@app.post("/speech/synthesize")
async def synthesize_speech(payload: SpeechSynthesisRequest):
    try:
        audio = await get_ai_client().synthesize(payload.text, payload.language_code, payload.pace)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    return {"audio_base64": audio, "mime_type": "audio/wav"}


# ---- Progress ----

def streak_length(days: set[date], today: date) -> int:
    """Days in a row with practice. A streak still counts today before today's practice is done."""
    day = today if today in days else today - timedelta(days=1)
    length = 0
    while day in days:
        length += 1
        day -= timedelta(days=1)
    return length


@app.get("/progress/{user_id}")
def progress(user_id: int, db: Db, utc_offset_minutes: Annotated[int, Query(ge=-840, le=840)] = 0):
    user = find_user(user_id, db)
    offset = timedelta(minutes=utc_offset_minutes)
    rows = db.query(PracticeActivity).filter_by(user_id=user.id).order_by(PracticeActivity.id.desc()).all()
    today = (utcnow() + offset).date()
    per_day = Counter((row.created_at + offset).date() for row in rows)
    counts = Counter(row.kind for row in rows)

    def average(kind: str) -> int | None:
        scores = [row.score for row in rows if row.kind == kind and row.score is not None]
        return round(sum(scores) / len(scores)) if scores else None

    return {
        "today_count": per_day[today],
        "streak": streak_length(set(per_day), today),
        "counts": {kind: counts[kind] for kind in ("conversation", "speaking", "listening")},
        "average_scores": {kind: average(kind) for kind in ("speaking", "listening")},
        "words": sum(row.words for row in rows),
        "speaking_seconds": sum(row.seconds for row in rows),
        "week": [{"date": day.isoformat(), "count": per_day[day]}
                 for day in (today - timedelta(days=back) for back in range(6, -1, -1))],
        "recent": [{"kind": row.kind, "ref": row.ref, "score": row.score,
                    "created_at": row.created_at.replace(tzinfo=timezone.utc).isoformat()} for row in rows[:8]],
    }
