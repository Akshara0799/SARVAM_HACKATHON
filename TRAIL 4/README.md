# LinguaVerse

A language learning app for 11 languages: Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia and English. You choose the language you speak and the language you want to learn, and every page follows that choice.

Built with React, Vite and TypeScript, FastAPI and SQLite, and Sarvam for speech and AI. LinguaVerse is a separate project from AccentVerse in TRAIL 3.

## Features

- **Lessons:** six units of everyday phrases, with audio at normal and slow speed, Latin spelling, and the meaning in your language
- **Lessons on any topic:** type a topic and the AI writes a short lesson
- **AI conversation:** speak or type in six situations. The partner replies in the language you are learning, with Latin spelling and a translation, corrects your mistakes, and suggests what to say next
- **Speaking practice:** record a phrase and see which words were understood
- **Listening practice and quizzes:** built from the lessons
- **Progress:** daily goal, streak, scores and history, counted from real practice
- **Switch language** at any time from the top bar. Progress is kept for each language

## Run it (Windows PowerShell)

Backend:

```powershell
Set-Location "TRAIL 4\backend"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env   # paste your key after SARVAM_API_KEY=
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```powershell
Set-Location "TRAIL 4\frontend"
npm install
npm run dev
```

Open http://localhost:5173 and allow the microphone when asked.

## The Sarvam key

Put the key only in `backend/.env`, which Git ignores. Never put it in `.env.example` or in frontend code. Restart the backend after changing it.

Without a key, lessons, quizzes and progress still work, and conversation replies are fixed course phrases marked as demo mode. Audio, recording and AI lessons need the key.

## Tests

```powershell
Set-Location "TRAIL 4\backend"
.\.venv\Scripts\python.exe -m pytest -q
Set-Location "..\frontend"
npm run lint
npm run build
```

## Limits

- Speaking practice compares the words speech recognition heard with the phrase. It does not grade accent or individual sounds.
- The built-in phrases have not been reviewed by native speakers of every language. Correct them in `backend/app/content.py`.
- There is no sign-in. The browser remembers a learner number, so do not store private data.
- Malayalam and Odia use Bulbul v3 voices, because the pinned Sarvam SDK lists no v4 voices for them.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how it fits together and [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) for a short demo.
