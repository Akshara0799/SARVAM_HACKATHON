from collections import Counter
from datetime import date, timedelta, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import AIUpstreamError, get_ai_client
from .config import settings
from .content import LANGUAGES, PHRASE_IDS, PHRASES, UNITS, course_view
from .database import Base, engine, get_db
from .models import Activity, Learner, PartnerChat, PartnerTurn, utcnow
from .partner import (
    LESSON_SCHEMA, REPLY_SCHEMA, SCENARIOS, clean_phrases, clean_reply, demo_reply, lesson_messages,
    opening_reply, partner_prompt,
)
from .practice import build_exercise, compare_speech
from .schemas import (
    ChatMessageRequest, ChatStartRequest, CustomLessonRequest, ExerciseResultRequest, LanguageCode,
    LearnerRequest, LearnerResponse, LessonCompleteRequest, SpeakingCheckRequest, SpeechSynthesisRequest,
)

UNIT_IDS = {unit["id"] for unit in UNITS}
HISTORY_TURNS = 16
MAX_AUDIO_BYTES = 10 * 1024 * 1024

Db = Annotated[Session, Depends(get_db)]

app = FastAPI(title="LinguaVerse API", version="2.0.0")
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


def find_learner(learner_id: int, db: Session) -> Learner:
    learner = db.get(Learner, learner_id)
    if not learner:
        raise HTTPException(404, "Learner not found")
    return learner


def check_unit(unit_id: str | None) -> None:
    if unit_id is not None and unit_id not in UNIT_IDS:
        raise HTTPException(404, "Unit not found")


def record(db: Session, learner: Learner, kind: str, ref: str = "", score: int | None = None) -> None:
    db.add(Activity(learner_id=learner.id, language=learner.target_language, kind=kind, ref=ref, score=score))


@app.get("/health")
def health():
    return {"status": "ok", "service": "linguaverse-api", "live": settings.live}


# ---- Languages and course ----

@app.get("/languages")
def languages():
    return [{"code": code, **info} for code, info in LANGUAGES.items()]


@app.get("/course")
def course(target: LanguageCode, base: LanguageCode):
    return {"target": target, "base": base, "units": course_view(target, base)}


@app.post("/lessons/complete")
def complete_lesson(payload: LessonCompleteRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    check_unit(payload.unit_id)
    record(db, learner, "lesson", payload.unit_id)
    db.commit()
    return {"completed": True}


@app.post("/lessons/custom")
async def custom_lesson(payload: CustomLessonRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    try:
        data = await get_ai_client().chat_json(lesson_messages(learner, payload.topic), "lesson", LESSON_SCHEMA)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    phrases = clean_phrases(data.get("phrases"))
    if not phrases:
        raise HTTPException(502, "The AI did not return any phrases. Please try again.")
    return {"title": str(data.get("title") or payload.topic), "phrases": phrases}


# ---- Learners ----

@app.post("/learners", response_model=LearnerResponse, status_code=201)
def create_learner(payload: LearnerRequest, db: Db):
    learner = Learner(**payload.model_dump())
    db.add(learner)
    db.commit()
    return LearnerResponse.model_validate(learner, from_attributes=True)


@app.get("/learners/{learner_id}", response_model=LearnerResponse)
def get_learner(learner_id: int, db: Db):
    return LearnerResponse.model_validate(find_learner(learner_id, db), from_attributes=True)


@app.put("/learners/{learner_id}", response_model=LearnerResponse)
def update_learner(learner_id: int, payload: LearnerRequest, db: Db):
    learner = find_learner(learner_id, db)
    for key, value in payload.model_dump().items():
        setattr(learner, key, value)
    db.commit()
    return LearnerResponse.model_validate(learner, from_attributes=True)


# ---- Conversation partner ----

@app.get("/scenarios")
def scenarios():
    return [{"id": key, "title": value["title"]} for key, value in SCENARIOS.items()]


@app.post("/conversation/start", status_code=201)
def start_conversation(payload: ChatStartRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    if payload.scenario not in SCENARIOS:
        raise HTTPException(404, "Scenario not found")
    reply = opening_reply(learner, payload.scenario)
    chat = PartnerChat(learner_id=learner.id, language=learner.target_language, scenario=payload.scenario)
    chat.turns.append(PartnerTurn(role="assistant", text=reply["text"]))
    db.add(chat)
    db.commit()
    return {"chat_id": chat.id, "reply": reply, "demo": not settings.live}


@app.post("/conversation/message")
async def conversation_message(payload: ChatMessageRequest, db: Db):
    chat = db.get(PartnerChat, payload.chat_id)
    if not chat:
        raise HTTPException(404, "Conversation not found")
    learner = find_learner(chat.learner_id, db)
    if chat.language != learner.target_language:
        raise HTTPException(409, "You switched languages. Start a new conversation.")

    spoken = sum(1 for turn in chat.turns if turn.role == "user")
    if settings.live:
        # The partner speaks first, so a stage note keeps user and assistant messages alternating.
        messages = [{"role": "system", "content": partner_prompt(learner, chat.scenario)},
                    {"role": "user", "content": "(The scene begins.)"}]
        recent = chat.turns[-HISTORY_TURNS:]
        if recent and recent[0].role == "user":
            recent = recent[1:]
        messages += [{"role": turn.role, "content": turn.text} for turn in recent]
        messages.append({"role": "user", "content": payload.message})
        try:
            data = await get_ai_client().chat_json(messages, "partner_reply", REPLY_SCHEMA)
        except AIUpstreamError as exc:
            raise ai_error(exc)
        reply = clean_reply(data)
        if not reply:
            raise HTTPException(502, "The AI sent an empty reply. Please try again.")
    else:
        reply = demo_reply(learner, spoken)

    # Saved only after a reply exists, so a failed message can simply be sent again.
    chat.turns.append(PartnerTurn(role="user", text=payload.message))
    chat.turns.append(PartnerTurn(role="assistant", text=reply["text"]))
    record(db, learner, "conversation", chat.scenario)
    db.commit()
    return {"reply": reply, "demo": not settings.live}


# ---- Speaking, listening and quizzes ----

@app.post("/speaking/check")
def check_speaking(payload: SpeakingCheckRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    result = compare_speech(payload.target, payload.transcript)
    if payload.transcript.strip():
        phrase_id = payload.phrase_id if payload.phrase_id in PHRASE_IDS else "custom"
        record(db, learner, "speaking", phrase_id, result["score"])
        db.commit()
    return result


@app.get("/exercises")
def exercises(target: LanguageCode, base: LanguageCode, unit_id: str | None = None,
              count: Annotated[int, Query(ge=1, le=30)] = 5):
    check_unit(unit_id)
    return {"questions": build_exercise(target, base, unit_id, count)}


@app.post("/exercises/complete")
def complete_exercise(payload: ExerciseResultRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    check_unit(payload.unit_id)
    correct = sum(answer.phrase_id == answer.chosen_id for answer in payload.answers)
    score = round(100 * correct / len(payload.answers))
    record(db, learner, payload.kind, payload.unit_id or "", score)
    db.commit()
    return {"correct": correct, "total": len(payload.answers), "score": score}


@app.post("/speech/transcribe")
async def transcribe_audio(language_code: Annotated[LanguageCode, Form()], file: UploadFile = File(...)):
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


def _average(values: list[int]) -> int | None:
    return round(sum(values) / len(values)) if values else None


@app.get("/progress/{learner_id}")
def progress(learner_id: int, db: Db, utc_offset_minutes: Annotated[int, Query(ge=-840, le=840)] = 0):
    learner = find_learner(learner_id, db)
    offset = timedelta(minutes=utc_offset_minutes)
    rows = db.query(Activity).filter_by(learner_id=learner.id).order_by(Activity.id.desc()).all()
    current = [row for row in rows if row.language == learner.target_language]
    today = (utcnow() + offset).date()
    per_day = Counter((row.created_at + offset).date() for row in rows)
    counts = Counter(row.kind for row in current)

    def scores(kind: str) -> list[int]:
        return [row.score for row in current if row.kind == kind and row.score is not None]

    return {
        "language": learner.target_language,
        "daily_goal": learner.daily_goal,
        "today_count": per_day[today],
        "streak": streak_length(set(per_day), today),
        "counts": {kind: counts[kind] for kind in ("lesson", "conversation", "speaking", "listening", "quiz")},
        "average_scores": {kind: _average(scores(kind)) for kind in ("speaking", "listening", "quiz")},
        "completed_units": sorted({row.ref for row in current if row.kind == "lesson"}),
        "week": [{"date": day.isoformat(), "count": per_day[day]}
                 for day in (today - timedelta(days=back) for back in range(6, -1, -1))],
        "recent": [{"kind": row.kind, "ref": row.ref, "score": row.score,
                    "text": PHRASES[row.language][row.ref]["text"] if row.kind == "speaking" and row.ref in PHRASE_IDS else None,
                    "created_at": row.created_at.replace(tzinfo=timezone.utc).isoformat()}
                   for row in current[:8]],
        "languages": [{"code": code, "count": count} for code, count in Counter(row.language for row in rows).most_common()],
    }
