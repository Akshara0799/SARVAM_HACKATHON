from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints, model_validator

from .content import LANGUAGES


def _known_language(code: str) -> str:
    if code not in LANGUAGES:
        raise ValueError(f"Unsupported language: {code}")
    return code


LanguageCode = Annotated[str, AfterValidator(_known_language)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Level = Literal["beginner", "intermediate", "advanced"]


class LearnerRequest(BaseModel):
    name: Annotated[Text, Field(max_length=100)]
    base_language: LanguageCode
    target_language: LanguageCode
    level: Level = "beginner"
    goal: Annotated[str, Field(max_length=300)] = ""
    daily_goal: Annotated[int, Field(ge=1, le=20)] = 3

    @model_validator(mode="after")
    def different_languages(self):
        if self.base_language == self.target_language:
            raise ValueError("Choose a language to learn that is different from the one you speak")
        return self


class LearnerResponse(LearnerRequest):
    id: int


class CodeRequest(BaseModel):
    code: Annotated[Text, Field(max_length=40)]


class CustomLessonRequest(BaseModel):
    learner_id: int
    topic: Annotated[Text, Field(max_length=120)]


class LessonCompleteRequest(BaseModel):
    learner_id: int
    unit_id: str


class ChatStartRequest(BaseModel):
    learner_id: int
    scenario: str


class ChatMessageRequest(BaseModel):
    chat_id: int
    message: Annotated[Text, Field(max_length=1000)]


class SpeakingCheckRequest(BaseModel):
    learner_id: int
    target: Annotated[Text, Field(max_length=500)]
    transcript: Annotated[str, Field(max_length=1000)]
    phrase_id: str | None = None


class Answer(BaseModel):
    phrase_id: str
    chosen_id: str


class ExerciseResultRequest(BaseModel):
    learner_id: int
    kind: Literal["listening", "quiz", "test", "checkpoint", "review"]
    ref: str = ""  # a unit id, or a level id for a checkpoint
    answers: Annotated[list[Answer], Field(min_length=1, max_length=30)]


class MatchCompleteRequest(BaseModel):
    learner_id: int
    unit_id: str
    mistakes: Annotated[int, Field(ge=0, le=1000)]


class SpeechSynthesisRequest(BaseModel):
    text: Annotated[Text, Field(max_length=2500)]
    language_code: LanguageCode
    pace: Annotated[float, Field(ge=0.5, le=2.0)] = 1.0
