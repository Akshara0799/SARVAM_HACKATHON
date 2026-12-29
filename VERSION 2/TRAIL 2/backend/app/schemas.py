from typing import Literal

from pydantic import BaseModel, Field


class OnboardingRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    target_role: str = Field(min_length=1, max_length=200)
    daily_minutes: int = Field(default=30, ge=5, le=480)
    language: str = "en-IN"
    experience_level: str = "beginner"


class UserResponse(BaseModel):
    id: int
    name: str
    target_role: str
    daily_minutes: int
    language: str
    experience_level: str


class RoadmapRequest(BaseModel):
    user_id: int
    goal_title: str | None = None
    description: str | None = None
    focus: str | None = None


class LessonResponse(BaseModel):
    id: int
    title: str
    summary: str | None = None
    content: str | None = None
    position: int
    estimated_minutes: int


class ModuleResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    position: int
    lessons: list[LessonResponse] = []


class RoadmapResponse(BaseModel):
    goal_id: int
    title: str
    modules: list[ModuleResponse]


class LessonCompleteRequest(BaseModel):
    user_id: int


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: str = "en-IN"
    level: str = Field(default="beginner", max_length=50)
    user_id: int | None = None
    conversation_id: int | None = None
    lesson_id: int | None = None


class ChatResponse(BaseModel):
    conversation_id: int
    role: str = "assistant"
    content: str


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: str


class ConversationResponse(BaseModel):
    id: int
    title: str
    messages: list[MessageResponse]


class SpeechSynthesisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language_code: Literal[
        "bn-IN", "en-IN", "gu-IN", "hi-IN", "kn-IN", "ml-IN",
        "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
    ] = "en-IN"
    speaker: str | None = None
    model: Literal["bulbul:v3", "bulbul:v4-flash"] = "bulbul:v4-flash"
    pace: float = Field(default=1.0, ge=0.5, le=2.0)


class QuizReviewRequest(BaseModel):
    user_id: int


class QuizGenerateRequest(BaseModel):
    user_id: int | None = None
    lesson_id: int | None = None
    topic: str | None = None
    question_count: int = Field(default=5, ge=1, le=20)


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    answer_index: int
    explanation: str | None = None


class QuizResponse(BaseModel):
    quiz_id: int
    title: str
    questions: list[QuizQuestion]


class QuizEvaluateRequest(BaseModel):
    quiz_id: int
    user_id: int | None = None
    answers: list[int] = Field(min_length=1)


class QuizEvaluationResponse(BaseModel):
    score: float
    passed: bool
    correct_answers: list[int]
