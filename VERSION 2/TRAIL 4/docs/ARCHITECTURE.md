# Architecture

```text
React pages  --/api-->  FastAPI  -->  SQLite (learners, activities, conversations)
                           |
                           +--> Sarvam chat (sarvam-105b): conversation partner, AI lessons
                           +--> Saaras v4: speech to text, told which language to expect
                           +--> Bulbul v4 Flash / v3: text to speech
```

## Backend (`backend/app`)

- `content.py`, `vocabulary.py`: languages, levels, units, phrases and words. Every language holds the same phrases, so any language can be taught from any other.
- `path.py`: which steps are done, what is unlocked, and when each word comes back for review.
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
| POST | `/learners/{id}/code`, `/learners/open` | Make a device code, and open a learner with one |
| GET | `/path/{learner_id}` | Levels, units, steps, what is unlocked and what comes next |
| POST | `/lessons/complete`, `/match/complete` | Finish the Learn or Match step |
| GET | `/review/{learner_id}` | Questions on words that are due |
| POST | `/lessons/custom` | Write a lesson with AI |
| POST | `/conversation/start`, `/conversation/message` | AI partner |
| POST | `/speech/transcribe`, `/speech/synthesize` | Speech |
| POST | `/speaking/check` | Compare speech with a phrase |
| GET, POST | `/exercises`, `/exercises/complete` | Listening, quizzes, unit tests and level tests |
| GET | `/progress/{learner_id}` | Progress in the current language |

## The path

Progress is worked out from saved activities each time, so nothing can get out of step. A unit is done when its test is passed at 80%, or when the test for its level is. The other four steps are guides and are not required. The order is enforced by the app, not the API.

## When something fails

Sarvam errors are shown to the learner, never replaced by made-up speech or replies. A conversation message is saved only once a reply arrives, so a failed message goes back into the text box to send again.
