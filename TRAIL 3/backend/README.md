# SkillSprint AI Backend

## Run

```powershell
cd "TRAIL 2/backend"
python -m pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Set `SARVAM_API_KEY` for live AI. The released official SDK is pinned to
`sarvamai==0.1.52`; current official PyPI and SDK verification did not provide
a compatible `0.1.53`, so that version is not required or assumed.

Bulbul v4 Flash uses language-specific, SDK-verified personas where available.
Malayalam and Odia currently fall back to the official Bulbul v3 `ishita` voice
because the published SDK does not yet expose the documented v4 personas for
those locales.

Text, roadmap, and quiz requests use a clearly labeled development fallback
only when `DEV_FALLBACK=true` and `SARVAM_API_KEY` is absent. There is no fake
speech: transcription and synthesis return `503` without credentials. API
credentials present: upstream status/body errors are forwarded.

## Configuration

- `DATABASE_URL`: SQLAlchemy URL (default SQLite file)
- `CORS_ORIGINS`: comma-separated frontend origins
- `SARVAM_CHAT_MODEL`: defaults to `sarvam-105b`
- `DEV_FALLBACK`: defaults to `true`

## Tests

```powershell
cd "TRAIL 2/backend"
python -m pytest -q
```
