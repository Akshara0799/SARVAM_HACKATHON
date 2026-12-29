# LinguaVerse

A language learning app for 11 languages: Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia and English. You choose the language you speak and the language you want to learn, and every page follows that choice.

Built with React, Vite and TypeScript, FastAPI and SQLite, and Sarvam for speech and AI. LinguaVerse is a separate project from AccentVerse in TRAIL 3.

## Features

- **Learning path:** three levels and 13 units, 88 words and phrases in each language. Every unit has five steps: Learn, Match, Listen, Speak and Test. Scoring 80% in the test opens the next unit
- **Level tests:** if you already know a level, pass its test to skip it
- **Review:** words come back after 1, 3, 7, 14 and 30 days. Missed ones come back straight away
- **Lessons on any topic:** type a topic and the AI writes a short lesson
- **AI conversation:** speak or type in six situations. The partner replies in the language you are learning, with Latin spelling and a translation, corrects your mistakes, and suggests what to say next
- **Speaking practice:** record a phrase and see which words were understood
- **Listening practice and quizzes:** free practice on any unit
- **Progress:** daily goal, streak, scores and history, counted from real practice
- **Continue on another device:** show your private code on the progress page and enter it on the other device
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
- The built-in phrases have not been reviewed by native speakers of every language. Correct phrases in `backend/app/content.py` and words in `backend/app/vocabulary.py`.
- There is no password. The browser remembers a learner number, and a device code opens the same progress elsewhere on the same server, so do not store private data.
- Malayalam and Odia use Bulbul v3 voices, because the pinned Sarvam SDK lists no v4 voices for them.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how it fits together and [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) for a short demo.
