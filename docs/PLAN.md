# Day-by-day plan

The hackathon ends at 12 AM IST on Dec 30, so **Dec 29 is the last full day**.

The first version of every file was written on Dec 25. The days below are for running it on real
clips, fixing what you find and committing that work. Commit on the day you do it.

## Day 1, Dec 25: Sarvam dubbing

Files: `lipdub/sarvam.py`, `lipdub/languages.py`, `lipdub/media.py`, `lipdub/config.py`

- [x] Push the code, and check that `.env` is not in the repository.
- [x] Run `python -m lipdub clip.mp4 --from en-IN --to hi-IN --no-lipsync`.
- [x] Listen to the Tamil. Try another `--register` if the tone is wrong.

RESULTS : 

**Result, Dec 25:** Dubbed an 11 second clip from English to Tamil on a Colab T4.
Voice: <what you heard>. Lips: <what you saw>. To fix next: <what looked wrong>.

**Done when** one clip speaks clear Hindi in the speaker's voice.

## Day 2, Dec 26: lip sync

Files: `lipdub/lipsync.py`, `lipdub/face.py`, `notebooks/lipdub_colab.ipynb`

- [ ] Run the notebook on a T4 GPU with the same clip.
- [ ] Check timing. In two short CPU tests the lips led the sound by 1 to 2 frames (40 to 80 ms).
- [ ] Watch `comparison.mp4` for a soft mouth, a visible edge around the jaw, or late lips.
- [ ] Try all three test clips. Note which kinds of video fail.

**Done when** one full clip is dubbed and lip-synced from start to finish.

## Day 3, Dec 27: web app

Files: `lipdub/server.py`, `lipdub/jobs.py`, `lipdub/pipeline.py`, `web/index.html`

- [ ] Open the app from the last cells of the notebook, and dub a clip in it.
- [ ] Ask someone who has not seen it to use it. Fix what confuses them.

**Done when** a new person can dub a clip without help.

## Day 4, Dec 28: languages and quality

Files: `lipdub/quality.py`, subtitles in `lipdub/pipeline.py`

- [ ] Dub the best clip into Hindi, Tamil and Telugu.
- [ ] Ask a native speaker to check each one. The speech check finds unclear audio, not a wrong
      translation.
- [ ] Choose the clips for the demo, and stop adding features.

**Done when** three languages are good enough to show.

## Day 5, Dec 29: demo and submission

Files: `docs/DEMO.md`, `README.md`

- [ ] Record the demo with the script in `docs/DEMO.md`.
- [ ] Follow the README on a fresh Colab runtime, exactly as a judge would.
- [ ] Submit by evening. Submission details are posted on the hackathon Discord.

## After the hackathon

Connect the engine to Kalantra's audio page through the same `/api/jobs` calls the web app uses.
