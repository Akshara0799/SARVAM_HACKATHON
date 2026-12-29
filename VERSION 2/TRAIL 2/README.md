# SkillSprint AI

**Learn anything. Speak any language. Grow every day.**

SkillSprint is a personal learning studio for setting a goal, following a tailored roadmap, asking a multilingual AI tutor, practicing with short quizzes, and keeping track of lesson progress.

## What works

- Roadmaps, lessons, quizzes and tutor replies in the learner's own language and level (11 languages).
- Quizzes written from the lesson the learner just read, and a retry of the questions they missed.
- Topic mastery worked out from quiz answers, not from lessons ticked off.
- Seven responsive pages: landing, onboarding, dashboard, roadmap, AI tutor, quiz, and progress.
- FastAPI backend with SQLite persistence for learner profiles, roadmaps, lessons, conversations, quiz attempts, and completions.
- Sarvam chat for tutoring and generated learning content, Saaras v4 for speech transcription, and Bulbul v4 Flash speech playback where a verified v4 persona is published in the installed SDK.
- Explicit development behavior: text features can use clearly identified development fallback content when no Sarvam key is configured; speech endpoints return `503` without a key.
- Voice questions are recorded in the browser and sent to the backend; API keys stay on the backend.

## Run locally (Windows PowerShell)

Use two terminals from the repository root.

### Backend

```powershell
Set-Location "TRAIL 2\backend"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item ..\.env.example .env
# Edit .env and add SARVAM_API_KEY for live Sarvam AI services.
python -m uvicorn app.main:app --reload --port 8000
```

The API docs are at `http://127.0.0.1:8000/docs`. SQLite tables are created on startup.

### Frontend

```powershell
Set-Location "TRAIL 2\frontend"
npm install
npm run dev
```

Open the URL printed by Vite (normally `http://localhost:5173`). The development proxy forwards `/api/*` requests to the backend.

For a separately hosted backend, set `VITE_API_BASE_URL` to its origin in the frontend environment and include the deployed frontend origin in backend `CORS_ORIGINS`.

## Sarvam AI

Set `SARVAM_API_KEY` in `TRAIL 2/backend/.env` or the backend host's secret configuration. The backend uses the latest verified published Sarvam Python SDK (`0.1.52`) for chat, speech-to-text (`saaras:v4`), and speech synthesis. It selects Bulbul v4 Flash personas by language where the SDK catalog contains a verified persona; Malayalam and Odia use Bulbul v3 until the documented v4 personas are available in a published compatible SDK. Without credentials, chat/roadmap/quiz functionality is explicitly identified as development fallback; voice routes do not fabricate successful audio or transcripts.

## Tests and production build

```powershell
Set-Location "TRAIL 2\backend"
python -m pytest

Set-Location "..\frontend"
npm run build
```

## Deployment

- `render.yaml` describes the FastAPI service.
- `vercel.json` describes the SPA build and client-side route fallback.
- Configure `SARVAM_API_KEY`, `CORS_ORIGINS`, and (for a separately hosted frontend) `VITE_API_BASE_URL` in the deployment environments. Never commit a real key.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the component layout and API flow, and [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) for a short walkthrough.
