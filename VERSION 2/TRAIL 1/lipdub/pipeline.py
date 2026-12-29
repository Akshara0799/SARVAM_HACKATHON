"""The whole job: video in, one lip-synced dub per language out."""

import traceback
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

from . import media
from .languages import TARGET_LANGUAGES, check_languages
from .quality import speech_match
from .sarvam import DubbingError, DubFiles, SarvamDubber

LABEL = "AI-generated dub. Voice and lip movements are synthetic."

Progress = Callable[[float, str], None]


@dataclass
class Result:
    """One finished language. File names are relative to the output folder."""

    language: str
    video: str
    comparison: str
    subtitles_srt: str | None = None
    subtitles_vtt: str | None = None
    lipsynced: bool = False
    speech_match: float | None = None
    warning: str | None = None

    def as_dict(self) -> dict:
        return {**asdict(self), "name": TARGET_LANGUAGES[self.language]}


def prepare(source: Path, out_dir: Path, max_seconds: float) -> Path:
    """Check the upload and convert it, before any credits are spent."""
    info = media.probe(source)
    if not info.width:
        raise media.MediaError("This file has no video.")
    if not info.has_audio:
        raise media.MediaError("This video has no sound to dub.")
    if info.duration > max_seconds:
        raise media.MediaError(
            f"This video is {info.duration:.0f} seconds long. The limit is {max_seconds:.0f}."
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    return media.normalise_video(source, out_dir / "original.mp4")


def finish_language(
    original: Path,
    dub: DubFiles,
    language: str,
    out_dir: Path,
    lipsync=None,
    dubber: SarvamDubber | None = None,
    progress: Progress = lambda fraction, message: None,
) -> Result:
    """Match the lips to one dub, then write the videos and subtitles."""
    folder = out_dir / language
    folder.mkdir(parents=True, exist_ok=True)
    speech = media.speech_wav(dub.vocals, folder / "speech_16k.wav")

    picture = original
    dub_seconds = media.probe(dub.audio).duration
    if dub_seconds > media.probe(original).duration + 0.1:
        picture = media.extend_video(original, dub_seconds, folder / "extended.mp4")
    warning = None
    if lipsync:
        try:
            picture = lipsync.run(picture, speech, folder / "synced.mp4", progress)
        except Exception as error:  # The dub is already paid for, so deliver it anyway.
            traceback.print_exc()
            lipsync = None
            warning = f"Lip sync failed, so the original lips were kept. {error}"

    video = media.mux(picture, dub.audio, folder / "dubbed.mp4", LABEL)
    comparison = media.side_by_side(original, video, folder / "comparison.mp4")
    result = Result(
        language=language,
        video=f"{language}/{video.name}",
        comparison=f"{language}/{comparison.name}",
        lipsynced=lipsync is not None,
        warning=warning,
    )

    if dub.subtitles:
        srt = dub.subtitles.read_text(encoding="utf-8-sig")
        (folder / "subtitles.srt").write_text(srt, encoding="utf-8")
        (folder / "subtitles.vtt").write_text(media.srt_to_vtt(srt), encoding="utf-8")
        result.subtitles_srt = f"{language}/subtitles.srt"
        result.subtitles_vtt = f"{language}/subtitles.vtt"
        if dubber:
            progress(1.0, "Checking the speech")
            result.speech_match = check_speech(dubber, speech, srt, language, folder)
    return result


def check_speech(
    dubber: SarvamDubber, speech: Path, srt: str, language: str, folder: Path
) -> float | None:
    """Transcribe the dub and compare it with the subtitles. Never fails the job."""
    try:
        parts = media.split_wav(speech, folder / "speech_parts")
        heard = " ".join(dubber.transcribe(part, language) for part in parts)
    except Exception as error:  # An optional check must not lose a finished dub.
        print(f"Speech check skipped for {language}: {error}")
        return None
    return round(speech_match(media.srt_text(srt), heard), 3)


def run(
    source: Path,
    out_dir: Path,
    targets: list[str],
    dubber: SarvamDubber | None = None,
    lipsync=None,
    source_language: str = "auto",
    register: str = "modern-colloquial",
    max_seconds: float = 60,
    own_audio: Path | None = None,
    sarvam_job_id: str | None = None,
    progress: Progress = lambda fraction, message: None,
) -> list[Result]:
    """Dub `source` into each target language.

    `own_audio` skips Sarvam and uses a recording you already have.
    `sarvam_job_id` downloads an earlier Sarvam job instead of paying for a new one.
    """
    check_languages(source_language, targets)
    progress(0.0, "Preparing the video")
    original = prepare(source, out_dir, max_seconds)

    if lipsync:
        progress(0.02, "Looking for a face")
        lipsync.check(original)

    def dubbing(fraction: float, message: str) -> None:
        progress(0.05 + 0.45 * fraction, message)

    if own_audio:
        if len(targets) != 1:
            raise ValueError("Your own audio can only be used with one target language.")
        dubs = {targets[0]: DubFiles(audio=own_audio, vocals=own_audio)}
    elif dubber is None:
        raise DubbingError("SARVAM_API_KEY is not set. Add it to your .env file.")
    elif sarvam_job_id:
        dubs = dubber.collect(sarvam_job_id, out_dir / "sarvam", targets, dubbing)
    else:
        dubs = dubber.dub(original, out_dir / "sarvam", targets, source_language, register, dubbing)

    results = []
    for index, (language, dub) in enumerate(dubs.items()):

        def syncing(
            fraction: float,
            message: str,
            index: int = index,
            name: str = TARGET_LANGUAGES[language],
        ) -> None:
            progress(0.5 + 0.5 * (index + fraction) / len(dubs), f"{name}: {message}")

        results.append(finish_language(original, dub, language, out_dir, lipsync, dubber, syncing))
    progress(1.0, "Done")
    return results
