# Architecture

```text
React + TypeScript (Vite)
  dashboard / accents / conversation / imitation / listening / progress
       |  JSON and recorded audio (/api/* in development)
       v
FastAPI + SQLAlchemy (SQLite by default)
       |
       +-- Sarvam chat: conversation partner
       +-- Saaras v4: speech to text
       +-- Bulbul v4 Flash: Indian English speech
Browser speech voices: British, American, Australian and Canadian English
```

## Backend

- `app/main.py`: routes, and progress worked out from saved practice
- `app/partner.py`: situations, prompt, reply format and demo replies
- `app/practice.py`: in-order comparison of a sentence with what was heard
- `app/ai.py`: Sarvam client, with a small cache of generated speech
- `app/models.py`: learners, conversations, messages and practice results

## Frontend

- `src/content.ts`: accents, sentences and listening passages
- `src/hooks/useAccentVoice.ts`: picks Sarvam or a browser voice for an accent
- `src/hooks/useAudioRecorder.ts`: one recording at a time, up to 28 seconds

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Status, and whether a Sarvam key is set |
| POST, GET | `/onboarding`, `/users/{user_id}` | Create or read a learner |
| GET | `/scenarios` | Conversation situations |
| POST | `/conversation/start`, `/conversation/message` | Talk with the partner |
| POST | `/pronunciation/analyze` | Compare a recording's words with the sentence |
| POST | `/listening/complete` | Save a listening score |
| POST | `/speech/transcribe`, `/speech/synthesize` | Speech in and out |
| GET | `/progress/{user_id}` | Streak, totals, scores and recent practice |

A conversation message is saved only after the partner replies, so a failed message can be sent again.
