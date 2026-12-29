# Sarvam AI Hackathon Projects

VERSION 1 contains four independent prototypes built for the Sarvam AI Year-End
Hackathon. Each project has its own purpose, dependencies, environment
configuration, and run instructions; they are not one combined application.

## Projects

| Folder | Project | What it does |
| --- | --- | --- |
| [`VERSION 1/TRAIL 1/`](./VERSION%201/TRAIL%201/) | Lip-sync dubbing for Indian languages | Uses Sarvam dubbing and speech services to translate a video, generate dubbed audio and subtitles, and optionally synchronize lip movements with MuseTalk. |
| [`VERSION 1/TRAIL 2/`](./VERSION%201/TRAIL%202/) | SkillSprint AI | A learning studio with personalized roadmaps, lessons, an AI tutor, quizzes, voice questions, and learning progress. |
| [`VERSION 1/TRAIL 3/`](./VERSION%201/TRAIL%203/) | AccentVerse | An English conversation and accent-learning MVP with accent exploration, turn-based conversation practice, recording, transcription comparison, and listening exercises. |
| [`VERSION 1/TRAIL 4/`](./VERSION%201/TRAIL%204/) | LinguaVerse | A language learning app for 11 languages, with lessons, an AI conversation partner, speaking and listening practice, quizzes, and progress. |

## Requirements

- Windows with PowerShell (commands below use PowerShell syntax)
- Python 3.10 or newer
- Node.js and npm for TRAIL 2, TRAIL 3 and TRAIL 4 in VERSION 1
- A Sarvam AI API key for live Sarvam features
- FFmpeg for local video processing in TRAIL 1
- An NVIDIA GPU is recommended for TRAIL 1 lip synchronization; CPU-friendly dubbing without lip sync is supported

Each project has its own dependency files. Install dependencies from that project's folder rather than the repository root.

## Run a project

### TRAIL 1 — Lip-sync dubbing

TRAIL 1 serves its web interface and API from one FastAPI process. From the repository root:

```powershell
Set-Location "VERSION 1\TRAIL 1"
if (-not (Test-Path .venv)) { py -m venv .venv }
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
notepad .env
.\.venv\Scripts\python.exe -m uvicorn lipdub.server:app --reload --port 8001
```

Add `SARVAM_API_KEY` to `.env` for live dubbing. The default `LIPSYNC=off` mode
does not download lip-sync model weights and leaves the original mouth movement
unchanged. Open [http://127.0.0.1:8001](http://127.0.0.1:8001).

For the GPU workflow, see the
[Colab notebook](https://colab.research.google.com/github/Akshara0799/SARVAM_HACKATHON/blob/main/VERSION%201/TRAIL%201/notebooks/lipdub_colab.ipynb)
and the [TRAIL 1 README](./VERSION%201/TRAIL%201/README.md). The first lip-sync run can
download several GB of model weights.

### TRAIL 2 — SkillSprint AI

Start the backend in one PowerShell terminal:

```powershell
Set-Location "VERSION 1\TRAIL 2\backend"
if (-not (Test-Path .venv)) { py -m venv .venv }
if (-not (Test-Path .env)) { Copy-Item ..\.env.example .env }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Start the frontend in a second terminal:

```powershell
Set-Location "VERSION 1\TRAIL 2\frontend"
npm install
npm run dev
```

Open the Vite URL (normally [http://localhost:5173](http://localhost:5173)).
The backend API documentation is at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### TRAIL 3 — AccentVerse

Start the backend in one PowerShell terminal:

```powershell
Set-Location "VERSION 1\TRAIL 3\backend"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m uvicorn app.main:app --reload --port 8000
```

Start the frontend in a second terminal:

```powershell
Set-Location "VERSION 1\TRAIL 3\frontend"
npm install
npm run dev
```

Open the Vite URL (normally [http://localhost:5173](http://localhost:5173)).
The backend API documentation is at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### TRAIL 4 — LinguaVerse

Start the backend in one PowerShell terminal:

```powershell
Set-Location "VERSION 1\TRAIL 4\backend"
if (-not (Test-Path .venv)) { py -m venv .venv }
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Start the frontend in a second terminal:

```powershell
Set-Location "VERSION 1\TRAIL 4\frontend"
npm install
npm run dev
```

Open the Vite URL (normally [http://localhost:5173](http://localhost:5173)).
The backend API documentation is at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

TRAIL 2, TRAIL 3 and TRAIL 4 use ports `8000` and `5173` by default. Run one of
those projects at a time, or configure different ports and update the matching
frontend proxy. TRAIL 1 defaults to backend port `8001`.

## Sarvam API keys and demo behavior

Each project has its own ignored `.env` file. Configure keys only in the
appropriate backend/project directory:

- TRAIL 1: `VERSION 1\TRAIL 1\.env`
- TRAIL 2: `VERSION 1\TRAIL 2\backend\.env`
- TRAIL 3: `VERSION 1\TRAIL 3\backend\.env`
- TRAIL 4: `VERSION 1\TRAIL 4\backend\.env`

The corresponding `.env.example` files document available settings. Never put
a real key in frontend code, commit it, or share it publicly. Restart the
backend after changing environment settings.

TRAIL 2 and TRAIL 4 provide development fallback behavior for some text
features when no key is configured. TRAIL 3 labels its text fallback as
development mode; its speech endpoints return a service-unavailable error
without live credentials. TRAIL 1 needs a Sarvam key for live dubbing.

## Tests and production builds

Run commands from the relevant project directory.

TRAIL 1:

```powershell
Set-Location "VERSION 1\TRAIL 1"
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

TRAIL 2:

```powershell
Set-Location "VERSION 1\TRAIL 2\backend"
.\.venv\Scripts\python.exe -m pytest
Set-Location "..\frontend"
npm run build
```

TRAIL 3:

```powershell
Set-Location "VERSION 1\TRAIL 3\backend"
.\.venv\Scripts\python.exe -m pytest
Set-Location "..\frontend"
npm run build
```

TRAIL 4:

```powershell
Set-Location "VERSION 1\TRAIL 4\backend"
.\.venv\Scripts\python.exe -m pytest
Set-Location "..\frontend"
npm run build
```

## Repository layout

```text
.
├── README.md
└── VERSION 1/
    ├── TRAIL 1/   # Sarvam video dubbing and optional lip synchronization
    ├── TRAIL 2/   # SkillSprint AI learning studio
    ├── TRAIL 3/   # AccentVerse English speaking practice
    └── TRAIL 4/   # LinguaVerse language learning app
```

For implementation details, deployment notes, and limitations, see each
project's own README:

- [TRAIL 1 documentation](./VERSION%201/TRAIL%201/README.md)
- [TRAIL 2 documentation](./VERSION%201/TRAIL%202/README.md)
- [TRAIL 3 documentation](./VERSION%201/TRAIL%203/README.md)
- [TRAIL 4 documentation](./VERSION%201/TRAIL%204/README.md)
