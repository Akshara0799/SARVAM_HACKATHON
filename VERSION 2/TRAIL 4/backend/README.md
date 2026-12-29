# LinguaVerse backend

FastAPI and SQLite. See the [main README](../README.md) for setup. API docs are at http://127.0.0.1:8000/docs while it runs.

| Setting | Meaning |
| --- | --- |
| `SARVAM_API_KEY` | Turns on speech, the AI partner and AI lessons |
| `SARVAM_CHAT_MODEL` | Defaults to `sarvam-105b` |
| `DATABASE_URL` | Defaults to `linguaverse.db` in this folder |
| `CORS_ORIGINS` | Comma-separated frontend addresses |

To change phrases, levels or the order of units, edit `app/content.py`. Words are in `app/vocabulary.py`, and the rules for unlocking and review are in `app/path.py`. `tests/test_content.py` checks that every language has every phrase in the right script.
