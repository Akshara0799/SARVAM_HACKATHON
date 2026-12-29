import secrets
from collections import Counter
from datetime import date, timedelta, timezone
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import AIUpstreamError, get_ai_client
from .config import settings
from .content import LANGUAGES, LEVELS, PHRASE_IDS, PHRASES, UNIT_BY_ID, course_view
from .database import Base, engine, get_db
from .models import Activity, Learner, LearnerCode, PartnerChat, PartnerTurn, utcnow
from .partner import (
    LESSON_SCHEMA, REPLY_SCHEMA, SCENARIOS, clean_phrases, clean_reply, demo_reply, lesson_messages,
    opening_reply, partner_prompt,
)
from .path import (
    ACTIVITY_KINDS, CHECKPOINT_SIZE, PASS_PERCENT, due_items, introduce, path_view, remember, test_size,
)
from .practice import build_questions, compare_speech
from .schemas import (
    ChatMessageRequest, ChatStartRequest, CodeRequest, CustomLessonRequest, ExerciseResultRequest, LanguageCode,
    LearnerRequest, LearnerResponse, LessonCompleteRequest, MatchCompleteRequest, SpeakingCheckRequest,
    SpeechSynthesisRequest,
)

LEVEL_UNITS = {level["id"]: level["units"] for level in LEVELS}
HISTORY_TURNS = 16
MAX_AUDIO_BYTES = 10 * 1024 * 1024
CODE_LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0, O, 1, I or L, which look alike

Db = Annotated[Session, Depends(get_db)]

app = FastAPI(title="LinguaVerse API", version="3.1.0")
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


def unit_items(unit_id: str) -> list[str]:
    if unit_id not in UNIT_BY_ID:
        raise HTTPException(404, "Unit not found")
    return UNIT_BY_ID[unit_id]["phrases"]


def level_items(level_id: str) -> list[str]:
    if level_id not in LEVEL_UNITS:
        raise HTTPException(404, "Level not found")
    return [phrase_id for unit_id in LEVEL_UNITS[level_id] for phrase_id in UNIT_BY_ID[unit_id]["phrases"]]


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
    unit_items(payload.unit_id)
    record(db, learner, "lesson", payload.unit_id)
    introduce(learner, payload.unit_id, db)
    db.commit()
    return {"completed": True}


@app.post("/match/complete")
def complete_match(payload: MatchCompleteRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    pairs = len(unit_items(payload.unit_id))
    score = round(100 * pairs / (pairs + payload.mistakes))
    record(db, learner, "match", payload.unit_id, score)
    db.commit()
    return {"score": score}


@app.get("/path/{learner_id}")
def learning_path(learner_id: int, db: Db):
    return path_view(find_learner(learner_id, db), db)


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


@app.post("/learners/{learner_id}/code")
def learner_code(learner_id: int, db: Db):
    """The learner's code for another device, made the first time they ask."""
    learner = find_learner(learner_id, db)
    saved = db.get(LearnerCode, learner.id)
    if not saved:
        saved = LearnerCode(learner_id=learner.id, code="".join(secrets.choice(CODE_LETTERS) for _ in range(12)))
        db.add(saved)
        db.commit()
    return {"code": "-".join(saved.code[start:start + 4] for start in range(0, 12, 4))}


@app.post("/learners/open", response_model=LearnerResponse)
def open_with_code(payload: CodeRequest, db: Db):
    code = "".join(char for char in payload.code.upper() if char.isalnum())
    saved = db.query(LearnerCode).filter_by(code=code).first()
    if not saved:
        raise HTTPException(404, "That code was not found. Check it and try again.")
    return LearnerResponse.model_validate(find_learner(saved.learner_id, db), from_attributes=True)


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
    result = compare_speech(payload.target, payload.transcript, learner.target_language)
    if payload.transcript.strip():
        phrase_id = payload.phrase_id if payload.phrase_id in PHRASE_IDS else "custom"
        record(db, learner, "speaking", phrase_id, result["score"])
        db.commit()
    return result


@app.get("/exercises")
def exercises(target: LanguageCode, base: LanguageCode, kind: Literal["listening", "quiz", "test", "checkpoint"],
              ref: str = ""):
    """Questions for free practice (no ref: the whole course), a unit step, a unit test or a level test."""
    if kind == "checkpoint":
        items, count = level_items(ref), CHECKPOINT_SIZE
    elif kind == "test":
        items, count = unit_items(ref), test_size(ref)
    else:
        items, count = (unit_items(ref), test_size(ref)) if ref else (PHRASE_IDS, 5)
    mode = {"listening": "listen", "quiz": "recall"}.get(kind, "mixed")
    return {"questions": build_questions(items, target, base, count, mode)}


@app.get("/review/{learner_id}")
def review(learner_id: int, db: Db):
    learner = find_learner(learner_id, db)
    items = due_items(learner, db)
    return {"questions": build_questions(items, learner.target_language, learner.base_language, len(items), "mixed")}


@app.post("/exercises/complete")
def complete_exercise(payload: ExerciseResultRequest, db: Db):
    learner = find_learner(payload.learner_id, db)
    results = {answer.phrase_id: answer.phrase_id == answer.chosen_id for answer in payload.answers}
    allowed, needed = PHRASE_IDS, 1
    if payload.kind == "checkpoint":
        allowed, needed = level_items(payload.ref), CHECKPOINT_SIZE
    elif payload.kind == "test":
        allowed, needed = unit_items(payload.ref), test_size(payload.ref)
    elif payload.ref:
        allowed = unit_items(payload.ref)
    if len(results) != len(payload.answers) or len(results) < needed or not set(results) <= set(allowed):
        raise HTTPException(400, "These answers do not match the exercise. Please start it again.")
    correct = sum(results.values())
    score = round(100 * correct / len(results))
    record(db, learner, payload.kind, payload.ref, score)
    remember(learner, results, db)
    db.commit()
    return {"correct": correct, "total": len(results), "score": score, "passed": score >= PASS_PERCENT}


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
        "counts": {kind: counts[kind] for kind in ACTIVITY_KINDS},
        "average_scores": {kind: _average(scores(kind)) for kind in ("speaking", "listening", "test")},
        "week": [{"date": day.isoformat(), "count": per_day[day]}
                 for day in (today - timedelta(days=back) for back in range(6, -1, -1))],
        "recent": [{"kind": row.kind, "ref": row.ref, "score": row.score,
                    "text": PHRASES[row.language][row.ref]["text"] if row.kind == "speaking" and row.ref in PHRASE_IDS else None,
                    "created_at": row.created_at.replace(tzinfo=timezone.utc).isoformat()}
                   for row in current[:8]],
        "languages": [{"code": code, "count": count} for code, count in Counter(row.language for row in rows).most_common()],
    }
