# Architecture

## Overview

```text
React + TypeScript (Vite)
  Landing / onboarding / dashboard / roadmap / tutor / quiz / progress
       | JSON + multipart audio (/api/* in development)
       v
FastAPI routes and Pydantic validation
  SQLAlchemy persistence (SQLite by default)
       |
       +-- Sarvam chat completions: tutor, lesson/roadmap and quiz content
       +-- Saaras v4: browser-recorded audio transcription
       +-- Bulbul v4 Flash: tutor response audio
```

The frontend is intentionally unauthenticated for the MVP. The onboarding response's integer user ID is stored in browser local storage and sent with learning actions. Conversations, goals, quiz attempts, and completed lessons are persisted by the API.

## Backend modules

- `app/config.py`: environment-backed settings, database URL, CORS origins, and Sarvam configuration.
- `app/database.py`, `app/models.py`: SQLAlchemy engine/session and persisted entities.
- `app/schemas.py`: request and response validation.
- `app/ai.py`: Sarvam SDK adapter and explicit no-key development behavior.
- `app/learning.py`: prompts, checks on AI-written roadmaps and quizzes, missed questions, and topic mastery.
- `app/main.py`: FastAPI routes for onboarding, roadmaps, lessons, tutor, speech, quizzes, progress, and health.

## API surface

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Service status |
| POST | `/onboarding` | Create a learner profile |
| POST / GET | `/roadmap`, `/roadmap/{goal_id}` | Create or retrieve a roadmap |
| GET / POST | `/lessons/{lesson_id}`, `/lessons/{lesson_id}/complete` | Read and complete lessons |
| POST / GET | `/tutor/chat`, `/tutor/conversations/{conversation_id}` | Tutor conversation and history |
| POST | `/speech/transcribe` | Saaras v4 audio transcription |
| POST | `/speech/synthesize` | Bulbul v4 Flash speech generation |
| POST | `/quiz/generate`, `/quiz/evaluate` | Quiz generation and evaluation |
| POST | `/quiz/review` | A quiz of the learner's missed questions, with no AI call |
| GET | `/progress/{user_id}` | Learner activity summary |

## AI content

Roadmaps and quizzes are requested with a JSON schema, checked, and tried a second time when the reply cannot be used. Questions without a valid answer are dropped. The tutor's instructions are sent as a system message and are never saved with the learner's messages.

## Failure behavior

Missing Sarvam credentials are never represented as successful speech. The text learning flow can run in a visibly labeled development mode for local demos. When live credentials are configured, upstream API errors remain visible to the caller.

The published `sarvamai==0.1.52` SDK currently contains Bulbul v4 Flash persona IDs for nine of the eleven UI languages. Until a compatible release exposes the documented Malayalam and Odia v4 personas, synthesis for those two languages uses the official Bulbul v3 model with its supported `ishita` voice.
