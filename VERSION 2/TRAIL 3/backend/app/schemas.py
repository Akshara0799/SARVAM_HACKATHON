from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

LanguageCode = Literal[
    "bn-IN", "en-IN", "gu-IN", "hi-IN", "kn-IN", "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Seconds = Annotated[float, Field(ge=0, le=60)]


class OnboardingRequest(BaseModel):
    name: Annotated[Text, Field(max_length=200)]
    target_role: Annotated[Text, Field(max_length=200)]
    daily_minutes: Annotated[int, Field(ge=5, le=480)] = 10
    language: LanguageCode = "en-IN"
    experience_level: Literal["beginner", "intermediate", "advanced"] = "beginner"


class UserResponse(OnboardingRequest):
    id: int


class ConversationStartRequest(BaseModel):
    user_id: int
    scenario: str


class ConversationMessageRequest(BaseModel):
    conversation_id: int
    message: Annotated[Text, Field(max_length=1000)]
    seconds: Seconds = 0  # length of the recording, or 0 when typed


class PronunciationRequest(BaseModel):
    user_id: int
    target: Annotated[Text, Field(max_length=500)]
    transcript: Annotated[str, Field(max_length=1000)]
    ref: Annotated[str, Field(max_length=100)] = ""
    seconds: Seconds = 0


class ListeningResultRequest(BaseModel):
    user_id: int
    exercise_id: Annotated[Text, Field(max_length=100)]
    correct: Annotated[int, Field(ge=0, le=50)]
    total: Annotated[int, Field(ge=1, le=50)]


class SpeechSynthesisRequest(BaseModel):
    text: Annotated[Text, Field(max_length=2500)]
    language_code: LanguageCode = "en-IN"
    pace: Annotated[float, Field(ge=0.5, le=2.0)] = 1.0
