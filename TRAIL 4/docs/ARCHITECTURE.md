# Architecture

```text
React pages  --/api-->  FastAPI  -->  SQLite (learners, activities, conversations)
                           |
                           +--> Sarvam chat (sarvam-105b): conversation partner, AI lessons
                           +--> Saaras v4: speech to text, told which language to expect
                           +--> Bulbul v4 Flash / v3: text to speech
```

## Backend (`backend/app`)

- `content.py`: languages and the built-in course. Every language holds the same phrases, so any language can be taught from any other.
- `practice.py`: compares speech with a phrase and builds quiz questions. No AI.
- `partner.py`: situations, prompts and reply formats for the AI.
- `ai.py`: the Sarvam SDK. Chat replies are requested as structured JSON, and recent audio is cached.
- `models.py`, `schemas.py`, `main.py`: saved data, request checks and routes.

## Routes

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Status, and whether a Sarvam key is set |
| GET | `/languages`, `/course`, `/scenarios` | Content |
| POST, GET, PUT | `/learners`, `/learners/{id}` | Profile and language choice |
| POST | `/lessons/complete`, `/lessons/custom` | Finish a lesson, write one with AI |
| POST | `/conversation/start`, `/conversation/message` | AI partner |
| POST | `/speech/transcribe`, `/speech/synthesize` | Speech |
| POST | `/speaking/check` | Compare speech with a phrase |
| GET, POST | `/exercises`, `/exercises/complete` | Listening and quiz |
| GET | `/progress/{learner_id}` | Progress in the current language |

## When something fails

Sarvam errors are shown to the learner, never replaced by made-up speech or replies. A conversation message is saved only once a reply arrives, so a failed message goes back into the text box to send again.
