# Lip sync dubbing for Indian languages

Upload a short video of someone talking. Get the same person speaking Hindi, Tamil, Telugu or
another Indian language, in their own voice, with lips that match the new words.

Built for the Sarvam AI Year-End Hackathon.
Built in the **Open Initiative** track (Open Track, Your Idea).

This project is stored in `TRAIL 1/` in the repository. From the cloned repository root, run
`Set-Location "TRAIL 1"` before following the commands below. SkillSprint AI is in `TRAIL 2/`.

## How it works

```
video ─► 25 fps copy ─► Sarvam Dubbing ─► dubbed voice ─► MuseTalk lip sync ─► final video
                         │  translates, clones the voice                       + subtitles
                         └► subtitles ─► Sarvam speech to text checks the dub
```

| Step | What does it |
|---|---|
| Translate and clone the voice | Sarvam Dubbing API |
| Subtitles | Sarvam Dubbing API |
| Check that the dub is clear | Sarvam Saaras speech to text, compared with the subtitles |
| Match the lips | MuseTalk 1.5, with MediaPipe finding the face |

Sarvam makes the voice. It has no lip sync product, so an open source model draws the mouth.

## Run it on Colab (recommended)

Lip sync needs an NVIDIA GPU. Open
[the notebook](https://colab.research.google.com/github/Akshara0799/SARVAM_HACKATHON/blob/main/TRAIL%201/notebooks/lipdub_colab.ipynb),
choose a T4 GPU, add `SARVAM_API_KEY` to Colab Secrets, and run the cells in order.

## Run it on your computer

You need Python 3.10 or newer and FFmpeg. The FastAPI server serves both the browser UI and API,
so there is no separate frontend server or Node.js install.

From the repository root, in Windows PowerShell:

```powershell
Set-Location "TRAIL 1"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env  # Add SARVAM_API_KEY; keep LIPSYNC=off for CPU-only use.
.\.venv\Scripts\python.exe -m uvicorn lipdub.server:app --reload --port 8001
```

Open `http://127.0.0.1:8001`. Port 8001 lets Trail 1 run alongside SkillSprint AI on port 8000.
With `LIPSYNC=off`, Sarvam creates the dubbed voice and subtitles, and the original lips remain
unchanged. This is the local CPU-friendly mode.

For lip sync, install `requirements-lipsync.txt`, set `LIPSYNC=on`, and use a GPU runtime such as
the included Colab notebook. The first run downloads several GB of model weights. CPU inference
is supported but very slow (about 4 seconds per frame on 4 cores).

### Command line

```bash
python -m lipdub clip.mp4 --from en-IN --to hi-IN ta-IN    # dub into two languages
python -m lipdub clip.mp4 --to hi-IN --job-id dub_123      # reuse a paid Sarvam job
python -m lipdub clip.mp4 --to hi-IN --audio voice.wav     # lip sync only, no Sarvam
```

Results go to `output/<clip name>/<language>/`: `dubbed.mp4`, `comparison.mp4` and `subtitles.srt`.

## Cost

Sarvam charges ₹40 per minute of video for each language on pay as you go, before GST
([pricing](https://docs.sarvam.ai/api/pricing)). A 20 second clip in one language is about ₹13.
The speech check adds under ₹1 a minute. `MAX_SECONDS` limits the length of an upload.

## When something goes wrong

- **No face in the clip:** with lip sync on, the app looks for a face before it calls Sarvam, so an
  unusable clip costs nothing.
- **Lip sync fails:** you still get the dubbed voice and subtitles, with the original lips and a note.
- **A job fails:** press **Try again**. If Sarvam already has the dubbing job, it is reused instead of
  paying for a new one.
- **Finished with a video:** press **Delete this video** to remove the upload and every dub from the
  server.

## What works best

- One person, facing the camera, with the mouth visible.
- 10 to 60 seconds. Set the spoken language yourself if you know it.
- The generated mouth is 256 pixels wide, so close-ups in 1080p look a little soft.
- Side views, several speakers and hands over the mouth are not handled yet.

## Consent

The app asks you to confirm that the speaker agreed before it clones a voice. Every output file
is marked as an AI-generated dub in its metadata. Tell your viewers too.

## Project layout

| Path | Purpose |
|---|---|
| `lipdub/sarvam.py` | Dubbing jobs and speech to text |
| `lipdub/lipsync.py`, `lipdub/face.py` | MuseTalk, face tracking and blending |
| `lipdub/media.py` | FFmpeg steps |
| `lipdub/pipeline.py` | Runs the whole job |
| `lipdub/server.py`, `lipdub/jobs.py`, `web/` | Web app, API and job queue |
| `notebooks/` | Colab notebook |
| `docs/PLAN.md` | Day-by-day plan |
| `docs/DEMO.md` | Demo video script and submission text |

Run the tests with `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt` and
`.\.venv\Scripts\python.exe -m pytest`. They need no key or GPU.

## Licences

This code is MIT. The models have their own terms, listed in [THIRD_PARTY.md](THIRD_PARTY.md).
