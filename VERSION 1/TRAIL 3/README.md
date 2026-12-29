# AccentVerse

AccentVerse is a hackathon-ready English conversation and accent-learning MVP with React, Vite, TypeScript, FastAPI and SQLite.

## Features

- Accent explorer for British, American, Australian, Canadian and Indian English
- Turn-based AI conversation partner with scenario and proficiency controls
- Browser microphone recording and playback
- Sarvam speech-to-text and text-to-speech integration through the backend
- Pronunciation transcript comparison with missing and additional word feedback
- Listening lab with an answer check and transcript reveal
- Daily speaking dashboard and progress view
- Explicit development fallback mode when `SARVAM_API_KEY` is unavailable

## Run locally

Backend:

```powershell
Set-Location "VERSION 1\TRAIL 3\backend"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
Set-Location "VERSION 1\TRAIL 3\frontend"
npm install
npm run dev
```

## Environment

Set `SARVAM_API_KEY` in `backend/.env` for live speech and language features. Never place a real key in frontend code or commit it.

The app remains usable without a key: text fallback content is clearly identified as development fallback, while speech endpoints return a meaningful service-unavailable error instead of fabricating transcripts or audio.

## API

- `GET /api/accents`
- `POST /api/conversation/start`
- `POST /api/conversation/message`
- `POST /api/speech/transcribe`
- `POST /api/speech/synthesize`
- `POST /api/pronunciation/analyze`
- `GET /api/progress/{user_id}`

## Transparency and limitations

- Regional accent groups contain many local varieties.
- Generated TTS is not an authentic recording or native accent-cloning evidence.
- Transcript comparison is not phoneme-level pronunciation analysis.
- Progress cards show sample activity unless backed by a live database record.
