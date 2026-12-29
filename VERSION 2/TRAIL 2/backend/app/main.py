import json
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import AIUpstreamError, get_ai_client, resolve_speech_voice
from .config import settings
from .database import Base, engine, get_db
from .learning import (
    QUIZ_SCHEMA, ROADMAP_SCHEMA, clean_questions, clean_roadmap, lesson_messages, missed_questions,
    module_mastery, quiz_messages, roadmap_messages, tutor_prompt,
)
from .models import Attempt, Conversation, Goal, Lesson, Message, Module, Progress, Quiz, User
from .schemas import *

app = FastAPI(title="SkillSprint AI", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)

HISTORY_MESSAGES = 20
MAX_AUDIO_BYTES = 10 * 1024 * 1024


def ai_error(error: AIUpstreamError) -> HTTPException:
    detail = error.detail
    if isinstance(detail, dict):
        detail = detail.get("error", detail)
    return HTTPException(status_code=error.status_code, detail=detail)


def set_ai_mode(response: Response) -> None:
    response.headers["X-AI-Mode"] = (
        "fallback" if not settings.sarvam_api_key and settings.dev_fallback else "live"
    )


async def generate(messages: list[dict[str, str]], name: str, schema: dict, clean):
    """AI content that passed its check, trying twice. None means development fallback should be used."""
    for _ in range(2):
        try:
            result = clean(await get_ai_client().chat_json(messages, name, schema))
        except AIUpstreamError as exc:
            raise ai_error(exc)
        if result:
            return result
        if not settings.sarvam_api_key:
            return None
    raise HTTPException(502, "The AI reply could not be used. Please try again.")


@app.get("/health")
def health():
    return {"status": "ok", "service": "skillsprint-ai"}


@app.post("/onboarding", response_model=UserResponse, status_code=201)
def onboarding(payload: OnboardingRequest, db: Annotated[Session, Depends(get_db)]):
    user = User(**payload.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/roadmap", response_model=RoadmapResponse, status_code=201)
async def create_roadmap(payload: RoadmapRequest, response: Response,
                         db: Annotated[Session, Depends(get_db)]):
    set_ai_mode(response)
    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(404, "User not found")
    goal_title = payload.goal_title or user.target_role
    focus = payload.focus or goal_title
    generated = await generate(roadmap_messages(user, goal_title, focus), "roadmap", ROADMAP_SCHEMA, clean_roadmap)
    if not generated:
        generated = fallback_roadmap(focus, goal_title)

    goal = Goal(user_id=user.id, title=generated["title"] or goal_title,
                description=payload.description)
    db.add(goal)
    db.flush()
    for mi, md in enumerate(generated["modules"]):
        module = Module(goal_id=goal.id, title=md["title"], description=md["description"], position=mi)
        db.add(module)
        db.flush()
        for li, ld in enumerate(md["lessons"]):
            db.add(Lesson(module_id=module.id, title=ld["title"], summary=ld["summary"],
                          position=li, estimated_minutes=ld["estimated_minutes"]))
    db.commit()
    db.refresh(goal)
    return RoadmapResponse(goal_id=goal.id, title=goal.title,
                           modules=[module_schema(m) for m in sorted(goal.modules, key=lambda m: m.position)])


def fallback_roadmap(topic: str, goal_title: str | None = None) -> dict:
    return {"title": f"[Development fallback] {goal_title or topic}", "modules": [
        {"title": "Foundations", "description": "Core concepts", "lessons": [
            {"title": f"Introduction to {topic}", "summary": "Understand the basics", "estimated_minutes": 15},
            {"title": "Key vocabulary", "summary": "Learn the essential terms", "estimated_minutes": 15}]},
        {"title": "Practice", "description": "Apply what you learn", "lessons": [
            {"title": "Hands-on exercise", "summary": "Complete a guided practice", "estimated_minutes": 25}]},
        {"title": "Review", "description": "Check and consolidate", "lessons": [
            {"title": "Final challenge", "summary": "Solve a real-world challenge", "estimated_minutes": 30}]},
    ]}


def module_schema(module: Module) -> ModuleResponse:
    lessons = [LessonResponse(id=x.id, title=x.title, summary=x.summary, content=x.content,
                              position=x.position, estimated_minutes=x.estimated_minutes)
               for x in sorted(module.lessons, key=lambda x: x.position)]
    return ModuleResponse(id=module.id, title=module.title, description=module.description,
                          position=module.position, lessons=lessons)


@app.get("/roadmap/{goal_id}", response_model=RoadmapResponse)
def get_roadmap(goal_id: int, db: Annotated[Session, Depends(get_db)]):
    goal = db.get(Goal, goal_id)
    if not goal:
        raise HTTPException(404, "Roadmap not found")
    return RoadmapResponse(goal_id=goal.id, title=goal.title,
                           modules=[module_schema(m) for m in sorted(goal.modules, key=lambda m: m.position)])


@app.get("/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: int, response: Response,
                     db: Annotated[Session, Depends(get_db)]):
    set_ai_mode(response)
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(404, "Lesson not found")
    if not lesson.content:
        try:
            content = await get_ai_client().chat(lesson_messages(lesson, lesson.module.goal.user))
        except AIUpstreamError as exc:
            raise ai_error(exc)
        if not settings.sarvam_api_key:
            # Not saved, so the real lesson is written once a key is added.
            return LessonResponse(id=lesson.id, title=lesson.title, summary=lesson.summary, content=content,
                                  position=lesson.position, estimated_minutes=lesson.estimated_minutes)
        lesson.content = content
        db.commit()
        db.refresh(lesson)
    return LessonResponse(id=lesson.id, title=lesson.title, summary=lesson.summary,
                          content=lesson.content, position=lesson.position,
                          estimated_minutes=lesson.estimated_minutes)


@app.post("/lessons/{lesson_id}/complete")
def complete_lesson(lesson_id: int, payload: LessonCompleteRequest,
                    db: Annotated[Session, Depends(get_db)]):
    if not db.get(Lesson, lesson_id):
        raise HTTPException(404, "Lesson not found")
    if not db.get(User, payload.user_id):
        raise HTTPException(404, "User not found")
    progress = db.query(Progress).filter_by(user_id=payload.user_id, lesson_id=lesson_id).first()
    if not progress:
        progress = Progress(user_id=payload.user_id, lesson_id=lesson_id)
        db.add(progress)
    progress.completed = True
    progress.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    return {"lesson_id": lesson_id, "user_id": payload.user_id, "completed": True}


@app.post("/tutor/chat", response_model=ChatResponse)
async def tutor_chat(payload: ChatRequest, response: Response,
                     db: Annotated[Session, Depends(get_db)]):
    set_ai_mode(response)
    if payload.user_id is not None and not db.get(User, payload.user_id):
        raise HTTPException(404, "User not found")
    conversation = None
    if payload.conversation_id:
        conversation = db.get(Conversation, payload.conversation_id)
        if not conversation or conversation.user_id != payload.user_id:
            raise HTTPException(404, "Conversation not found")
    if not conversation:
        conversation = Conversation(user_id=payload.user_id)
        db.add(conversation)
        db.flush()
    db.add(Message(conversation_id=conversation.id, role="user", content=payload.message))
    db.flush()
    history = db.query(Message).filter_by(conversation_id=conversation.id).order_by(Message.created_at, Message.id).all()
    messages = [{"role": m.role if m.role in ("user", "assistant") else "user", "content": m.content} for m in history]
    messages = messages[-HISTORY_MESSAGES:]
    if messages[0]["role"] == "assistant":
        messages = messages[1:]
    lesson = db.get(Lesson, payload.lesson_id) if payload.lesson_id else None
    messages.insert(0, {"role": "system", "content": tutor_prompt(payload.language, payload.level, lesson)})
    try:
        reply = await get_ai_client().chat(messages)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    db.add(Message(conversation_id=conversation.id, role="assistant", content=reply))
    db.commit()
    return ChatResponse(conversation_id=conversation.id, content=reply)


@app.get("/tutor/conversations/{conversation_id}", response_model=ConversationResponse)
def conversation_history(conversation_id: int, db: Annotated[Session, Depends(get_db)]):
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(404, "Conversation not found")
    messages = [MessageResponse(id=m.id, role=m.role, content=m.content,
                                created_at=m.created_at.isoformat())
                for m in sorted(conversation.messages, key=lambda m: (m.created_at, m.id))]
    return ConversationResponse(id=conversation.id, title=conversation.title, messages=messages)


@app.post("/speech/transcribe")
async def transcribe_audio(file: UploadFile = File(...),
                           language_code: str = Form("unknown"),
                           db: Annotated[Session, Depends(get_db)] = None):
    if not settings.sarvam_api_key:
        raise HTTPException(503, "Speech transcription requires SARVAM_API_KEY")
    audio = await file.read(MAX_AUDIO_BYTES + 1)
    if not audio:
        raise HTTPException(400, "Empty audio file")
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(413, "The recording is too long. Keep it under 30 seconds.")
    try:
        result = await get_ai_client().transcribe(audio, file.filename or "audio.wav", language_code)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    return result


@app.post("/speech/synthesize")
async def synthesize_speech(payload: SpeechSynthesisRequest):
    if not settings.sarvam_api_key:
        raise HTTPException(503, "Speech synthesis requires SARVAM_API_KEY")
    speaker, model = resolve_speech_voice(payload.language_code, payload.model, payload.speaker)
    try:
        audio = await get_ai_client().synthesize(payload.text, payload.language_code, speaker, model, payload.pace)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    return {"audio_base64": audio, "mime_type": "audio/wav", "model": model, "speaker": speaker}


@app.post("/quiz/generate", response_model=QuizResponse, status_code=201)
async def generate_quiz(payload: QuizGenerateRequest, response: Response,
                        db: Annotated[Session, Depends(get_db)]):
    set_ai_mode(response)
    lesson = None
    if payload.lesson_id:
        lesson = db.get(Lesson, payload.lesson_id)
        if not lesson:
            raise HTTPException(404, "Lesson not found")
    user = db.get(User, payload.user_id) if payload.user_id else lesson.module.goal.user if lesson else None
    if payload.user_id and not user:
        raise HTTPException(404, "User not found")
    topic = lesson.title if lesson else payload.topic or "general knowledge"
    messages = quiz_messages(topic, payload.question_count, user.language if user else "en-IN",
                             user.experience_level if user else "beginner", lesson)

    def clean(data: dict) -> dict | None:
        found = clean_questions(data, payload.question_count)
        return {"title": str(data.get("title") or f"{topic} Quiz")[:300], "questions": found} if found else None

    generated = await generate(messages, "quiz", QUIZ_SCHEMA, clean)
    if not generated:
        generated = fallback_quiz(topic, payload.question_count)
    return save_quiz(generated["title"], generated["questions"], payload.lesson_id, db)


def save_quiz(title: str, questions: list[dict], lesson_id: int | None, db: Session) -> QuizResponse:
    quiz = Quiz(lesson_id=lesson_id, title=title, questions_json=json.dumps(questions, ensure_ascii=False))
    db.add(quiz)
    db.commit()
    return QuizResponse(quiz_id=quiz.id, title=quiz.title, questions=[QuizQuestion(**q) for q in questions])


@app.post("/quiz/review", response_model=QuizResponse, status_code=201)
def review_quiz(payload: QuizReviewRequest, db: Annotated[Session, Depends(get_db)]):
    """A quiz of the questions this learner last answered wrongly. No AI call."""
    questions = missed_questions(payload.user_id, db)
    if not questions:
        raise HTTPException(404, "Nothing to review. You have no missed questions.")
    return save_quiz("Questions to try again", questions, None, db)


def fallback_quiz(topic: str, count: int) -> dict:
    samples = [
        ("Which is the best first step when learning {topic}?",
         ["Review the fundamentals", "Skip practice", "Memorize without context", "Avoid examples"], 0,
         "A strong foundation makes later practice easier."),
        ("What helps you remember {topic} for longer?",
         ["Practising again after a few days", "Reading it once", "Studying only at night", "Never testing yourself"], 0,
         "Coming back to a topic after a gap strengthens memory."),
        ("You are stuck on a {topic} exercise. What should you try first?",
         ["Give up", "Copy an answer", "Break it into smaller steps", "Start a new topic"], 2,
         "Smaller steps show you which part is unclear."),
        ("How can you check that you understand {topic}?",
         ["Count the pages you read", "Explain it in your own words", "Highlight every line", "Watch it at double speed"], 1,
         "Explaining an idea quickly shows any gaps."),
        ("What is a good way to use a mistake in {topic}?",
         ["Ignore it", "Hide it", "Repeat it", "Find out why it happened"], 3,
         "Knowing the cause stops the same mistake next time."),
    ]
    questions = []
    for index in range(count):
        question, options, answer, explanation = samples[index % len(samples)]
        questions.append({"question": question.replace("{topic}", topic), "options": options, "answer_index": answer,
                          "explanation": explanation})
    return {"title": f"[Development fallback] {topic} Quiz", "questions": questions}


@app.post("/quiz/evaluate", response_model=QuizEvaluationResponse)
def evaluate_quiz(payload: QuizEvaluateRequest, db: Annotated[Session, Depends(get_db)]):
    quiz = db.get(Quiz, payload.quiz_id)
    if not quiz:
        raise HTTPException(404, "Quiz not found")
    questions = json.loads(quiz.questions_json)
    if len(payload.answers) != len(questions):
        raise HTTPException(400, "Answers must contain one value per question")
    correct = [i for i, (answer, question) in enumerate(zip(payload.answers, questions))
               if answer == question["answer_index"]]
    score = round(len(correct) / len(questions), 4) if questions else 0.0
    attempt = Attempt(quiz_id=quiz.id, user_id=payload.user_id,
                      answers_json=json.dumps(payload.answers), score=score,
                      passed=score >= 0.7)
    db.add(attempt)
    db.commit()
    return QuizEvaluationResponse(score=score, passed=attempt.passed, correct_answers=correct)


@app.get("/progress/{user_id}")
def get_progress(user_id: int, db: Annotated[Session, Depends(get_db)]):
    if not db.get(User, user_id):
        raise HTTPException(404, "User not found")
    rows = db.query(Progress).filter_by(user_id=user_id).all()
    attempts = db.query(Attempt).filter_by(user_id=user_id).all()
    average_quiz_score = (
        round(sum(attempt.score for attempt in attempts) / len(attempts) * 100, 1)
        if attempts else None
    )
    return {
        "user_id": user_id,
        "completed_lessons": sum(1 for r in rows if r.completed),
        "total_attempted_lessons": len(rows),
        "lessons": [{"lesson_id": r.lesson_id, "completed": r.completed,
                     "completed_at": r.completed_at.replace(tzinfo=timezone.utc).isoformat() if r.completed_at else None}
                    for r in rows],
        "quiz_attempts": len(attempts),
        "average_quiz_score": average_quiz_score,
        "missed_questions": len(missed_questions(user_id, db)),
        "mastery": module_mastery(user_id, db),
    }
