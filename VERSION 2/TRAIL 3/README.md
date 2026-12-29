# AccentVerse

English speaking practice: talk with an AI partner, compare accents, repeat sentences and train your listening. Built with React, Vite and TypeScript, FastAPI and SQLite, and Sarvam for speech and AI.

## Features

- **AI conversation:** speak or type in six situations, such as a job interview or an airport check-in. The partner remembers the conversation, corrects your mistakes in the language you choose, and suggests what to say next
- **Accent explorer:** hear one sentence in British, American, Australian, Canadian and Indian English, and learn what to listen for
- **Imitation studio:** 12 sentences for everyday life, work and tricky sounds. Record one to see which words were understood and how fast you spoke
- **Listening lab:** five passages at three levels, in any accent your browser has, at normal or slow speed
- **Progress:** streak, words used, time recorded, scores and history, all counted from real practice

## Run it (Windows PowerShell)

Backend:

```powershell
Set-Location "TRAIL 3\backend"
if (-not (Test-Path .venv)) { py -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env   # paste your key after SARVAM_API_KEY=
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```powershell
Set-Location "TRAIL 3\frontend"
npm install
npm run dev
```

Open http://localhost:5173 and allow the microphone when asked.

## The Sarvam key

Put the key only in `backend/.env`, which Git ignores. Never put it in `.env.example` or in frontend code. Restart the backend after changing it.

Without a key, conversation replies are fixed lines marked as demo mode, and recording is off. Accents and listening still work with your browser's voices.

## Accent voices

Sarvam's English voices are Indian English. The other accents use the voices of your browser and device, so they differ from one computer to the next. An accent with no voice is switched off instead of being played in the wrong accent. Microsoft Edge usually has the widest choice.

## Tests

```powershell
Set-Location "TRAIL 3\backend"
.\.venv\Scripts\python.exe -m pytest -q
Set-Location "..\frontend"
npm run lint
npm run build
```

## Limits

- Speaking practice compares the words speech recognition heard with the sentence. It does not grade accent or individual sounds.
- The accents are computer voices, not recordings of people. Each country has many more accents than one voice can show.
- There is no sign-in. The browser remembers a learner number, so do not store private data.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how it fits together and [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) for a short demo.
