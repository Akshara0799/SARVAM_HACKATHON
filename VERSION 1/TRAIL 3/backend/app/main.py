import json
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import AIUpstreamError, get_ai_client, resolve_speech_voice
from .config import settings
from .database import Base, engine, get_db
from .models import Attempt, Conversation, Goal, Lesson, Message, Module, Progress, Quiz, User
from .schemas import *

app = FastAPI(title="AccentVerse API", version="1.0.0")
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


def set_ai_mode(response: Response) -> None:
    response.headers["X-AI-Mode"] = (
        "fallback" if not settings.sarvam_api_key and settings.dev_fallback else "live"
    )


@app.get("/health")
def health():
    return {"status": "ok", "service": "accentverse-api"}


@app.get("/accents")
def get_accents():
    return [
        {"name": "British English", "region": "United Kingdom", "variation": "London, Scottish, Welsh and Northern Irish varieties"},
        {"name": "American English", "region": "United States", "variation": "Southern, Midwestern, Western and Northeastern varieties"},
        {"name": "Australian English", "region": "Australia", "variation": "Broad, general and cultivated styles"},
        {"name": "Canadian English", "region": "Canada", "variation": "Regional varieties across provinces"},
        {"name": "Indian English", "region": "India", "variation": "Many regional and multilingual varieties"},
    ]


@app.post("/conversation/start")
async def start_conversation(payload: dict):
    scenario = str(payload.get("scenario", "Casual conversation"))
    level = str(payload.get("level", "Intermediate"))
    return {
        "conversation_id": 1,
        "message": f"Hi! Let's practise {scenario.lower()} at a {level.lower()} level. Tell me what you would like to discuss.",
        "demo": not bool(settings.sarvam_api_key),
    }


@app.post("/conversation/message")
async def conversation_message(payload: dict):
    message = str(payload.get("message", "")).strip()
    scenario = str(payload.get("scenario", "Casual conversation"))
    if not message:
        raise HTTPException(400, "Message is required")
    if not settings.sarvam_api_key:
        return {
            "message": "[Development fallback] Add one specific detail to your response, then ask me a follow-up question about the situation.",
            "demo": True,
        }
    try:
        reply = await get_ai_client().chat([
            {"role": "system", "content": f"You are an English conversation partner for this scenario: {scenario}. Respond briefly and helpfully."},
            {"role": "user", "content": message},
        ])
        return {"message": reply, "demo": False}
    except AIUpstreamError as exc:
        raise ai_error(exc)


@app.post("/pronunciation/analyze")
async def analyze_pronunciation(payload: dict):
    target = str(payload.get("target", "")).lower()
    transcript = str(payload.get("transcript", "")).lower()
    target_words = [word.strip(".,!?;:") for word in target.split() if word.strip(".,!?;:")]
    transcript_words = [word.strip(".,!?;:") for word in transcript.split() if word.strip(".,!?;:")]
    target_set = set(target_words)
    transcript_set = set(transcript_words)
    missing = list(dict.fromkeys(word for word in target_words if word not in transcript_set))
    extra = list(dict.fromkeys(word for word in transcript_words if word not in target_set))
    return {
        "target": target,
        "transcript": transcript,
        "missing_words": missing,
        "additional_words": extra,
        "speaking_duration_seconds": payload.get("speaking_duration_seconds"),
        "note": "This result compares words in transcripts. It does not measure phonemes or establish accent accuracy.",
    }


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
    try:
        ai = get_ai_client()
        prompt = (
            f"Create a practical 3-module roadmap for {payload.goal_title or user.target_role}. "
            f"Experience: {user.experience_level}. Daily time: {user.daily_minutes} minutes. "
            f"Return JSON: {{\"title\":\"...\",\"modules\":[{{\"title\":\"...\",\"description\":\"...\","
            f"\"lessons\":[{{\"title\":\"...\",\"summary\":\"...\",\"estimated_minutes\":15}}]}}]}}"
        )
        raw = await ai.chat([{"role": "system", "content": "Return valid JSON only."}, {"role": "user", "content": prompt}])
        try:
            generated = json.loads(raw)
        except json.JSONDecodeError:
            if settings.sarvam_api_key:
                raise HTTPException(502, "AI returned invalid roadmap JSON")
            generated = fallback_roadmap(
                payload.focus or payload.goal_title or user.target_role,
                payload.goal_title or user.target_role,
            )
    except AIUpstreamError as exc:
        raise ai_error(exc)

    goal = Goal(user_id=user.id, title=generated.get("title", payload.goal_title or user.target_role),
                description=payload.description)
    db.add(goal)
    db.flush()
    for mi, md in enumerate(generated.get("modules", [])[:8]):
        module = Module(goal_id=goal.id, title=md.get("title", f"Module {mi + 1}"),
                        description=md.get("description"), position=mi)
        db.add(module)
        db.flush()
        for li, ld in enumerate(md.get("lessons", [])[:20]):
            db.add(Lesson(module_id=module.id, title=ld.get("title", f"Lesson {li + 1}"),
                          summary=ld.get("summary"), content=ld.get("content"),
                          position=li, estimated_minutes=int(ld.get("estimated_minutes", 15))))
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
            ai = get_ai_client()
            content = await ai.chat([
                {"role": "system", "content": "Write concise, beginner-friendly lesson content in Markdown."},
                {"role": "user", "content": f"Lesson: {lesson.title}. Summary: {lesson.summary or 'SkillSprint lesson'}"},
            ])
        except AIUpstreamError as exc:
            raise ai_error(exc)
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
        if not conversation:
            raise HTTPException(404, "Conversation not found")
    if not conversation:
        conversation = Conversation(user_id=payload.user_id)
        db.add(conversation)
        db.flush()
    db.add(Message(conversation_id=conversation.id, role="user", content=payload.message))
    db.flush()
    history = db.query(Message).filter_by(conversation_id=conversation.id).order_by(Message.created_at, Message.id).all()
    messages = [{"role": m.role if m.role in ("user", "assistant") else "user", "content": m.content} for m in history]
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
    audio = await file.read()
    if not audio:
        raise HTTPException(400, "Empty audio file")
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
    topic = payload.topic or "this lesson"
    if payload.lesson_id:
        lesson = db.get(Lesson, payload.lesson_id)
        if not lesson:
            raise HTTPException(404, "Lesson not found")
        topic = lesson.title
    prompt = (
        f"Generate {payload.question_count} multiple-choice questions about {topic}. "
        "Return JSON only: {\"title\":\"...\",\"questions\":[{\"question\":\"...\","
        "\"options\":[\"A\",\"B\",\"C\",\"D\"],\"answer_index\":0,\"explanation\":\"...\"}]}"
    )
    try:
        raw = await get_ai_client().chat([
            {"role": "system", "content": "Return valid JSON only."},
            {"role": "user", "content": prompt},
        ])
        try:
            generated = json.loads(raw)
        except json.JSONDecodeError:
            if settings.sarvam_api_key:
                raise HTTPException(502, "AI returned invalid quiz JSON")
            generated = fallback_quiz(topic, payload.question_count)
    except AIUpstreamError as exc:
        raise ai_error(exc)
    questions = generated.get("questions", [])[:payload.question_count]
    quiz = Quiz(lesson_id=payload.lesson_id, title=generated.get("title", f"{topic} Quiz"),
                questions_json=json.dumps(questions))
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return QuizResponse(quiz_id=quiz.id, title=quiz.title,
                        questions=[QuizQuestion(**q) for q in questions])


def fallback_quiz(topic: str, count: int) -> dict:
    questions = [{
        "question": f"Which is the best first step when learning {topic}?",
        "options": ["Review the fundamentals", "Skip practice", "Memorize without context", "Avoid examples"],
        "answer_index": 0,
        "explanation": "A strong foundation makes later practice easier.",
    } for _ in range(count)]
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
                     "completed_at": r.completed_at.isoformat() if r.completed_at else None}
                    for r in rows],
        "quiz_attempts": len(attempts),
        "average_quiz_score": average_quiz_score,
    }
