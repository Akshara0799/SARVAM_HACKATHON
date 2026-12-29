"""Sarvam AI: dubbing jobs and speech to text.

Dubbing is asynchronous: create a job, upload the video to a signed URL, start
it, wait, then download one file per language and format.
"""

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import httpx
from pydantic import ValidationError
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from .languages import check_languages

# `audio` keeps the background sound, for the final video. `audio_vocals` is the
# voice alone, which the lip sync model follows more accurately.
EXPORTS = {"audio": "dub.wav", "audio_vocals": "voice.wav", "srt": "subtitles.srt"}

JOB_FILE = "sarvam_job_id.txt"

Progress = Callable[[float, str], None]


def _start_was_submitted(error: ValidationError) -> bool:
    """Recognize an accepted start response that the SDK's response model rejects."""
    details = error.errors()
    allowed_missing_fields = {("data", "job_id"), ("data", "status")}
    locations = [detail.get("loc") for detail in details]
    if (
        not details
        or len(details) > len(allowed_missing_fields)
        or len(set(locations)) != len(locations)
        or any(
            detail.get("type") != "missing" or detail.get("loc") not in allowed_missing_fields
            for detail in details
        )
    ):
        return False
    response_data = details[0].get("input")
    return (
        isinstance(response_data, dict)
        and isinstance(response_data.get("project_id"), str)
        and bool(response_data["project_id"])
        and response_data.get("task_submitted") is True
        and all(detail.get("input") == response_data for detail in details)
    )


class DubbingError(RuntimeError):
    pass


@dataclass(frozen=True)
class DubFiles:
    """Downloaded files for one language."""

    audio: Path
    vocals: Path
    subtitles: Path | None = None


def explain(error: ApiError) -> str:
    if error.status_code in (401, 403):
        return "Sarvam rejected the API key. Check SARVAM_API_KEY in your .env file."
    if error.status_code == 402:
        return "Your Sarvam account is out of credits."
    if error.status_code == 429:
        return "Sarvam's rate limit was reached. Wait a minute and try again."
    body = error.body
    if isinstance(body, dict):
        detail = body.get("error", body)
        if isinstance(detail, dict):
            detail = detail.get("message", detail)
        body = detail
    return f"Sarvam returned an error ({error.status_code}): {body}"


@contextmanager
def clear_errors() -> Iterator[None]:
    """Turn SDK and network errors into messages a user can act on."""
    try:
        yield
    except ApiError as error:
        raise DubbingError(explain(error)) from error
    except httpx.HTTPError as error:
        raise DubbingError(f"Lost the connection to Sarvam: {error}") from error


class SarvamDubber:
    def __init__(
        self,
        api_key: str,
        client: SarvamAI | None = None,
        poll_seconds: float = 10,
        timeout_seconds: float = 45 * 60,
        sleep: Callable[[float], None] = time.sleep,
    ):
        if not api_key and client is None:
            raise DubbingError("SARVAM_API_KEY is not set. Add it to your .env file.")
        self.client = client or SarvamAI(api_subscription_key=api_key)
        self.poll_seconds = poll_seconds
        self.timeout_seconds = timeout_seconds
        self.sleep = sleep

    def dub(
        self,
        video: Path,
        out_dir: Path,
        targets: list[str],
        source: str = "auto",
        register: str = "modern-colloquial",
        progress: Progress = lambda fraction, message: None,
    ) -> dict[str, DubFiles]:
        """Dub into every target language with one job. Returns the languages that worked."""
        check_languages(source, targets)
        with clear_errors():
            job_id = self._start(video, out_dir, targets, source, register, progress)
        return self.collect(job_id, out_dir, targets, progress)

    def _start(self, video, out_dir, targets, source, register, progress) -> str:
        progress(0.02, "Uploading to Sarvam")
        job = self.client.dubbing.create(
            source_language_code=source,
            target_language_codes=targets,
            export_options=list(EXPORTS),
            voice_cloning=True,
            num_speakers=1,
            register=register,
            job_name=video.stem,
        ).data
        self.client.dubbing.upload(job.upload_url, video, content_type="video/mp4")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / JOB_FILE).write_text(job.job_id)
        try:
            self.client.dubbing.start(job_id=job.job_id)
        except ApiError:
            (out_dir / JOB_FILE).unlink()  # It never started, so there is nothing to resume.
            raise
        except ValidationError as error:
            if not _start_was_submitted(error):
                raise
        return job.job_id

    def collect(
        self,
        job_id: str,
        out_dir: Path,
        targets: list[str],
        progress: Progress = lambda fraction, message: None,
    ) -> dict[str, DubFiles]:
        """Wait for a started job and download its files. Also resumes an earlier job."""
        with clear_errors():
            return self._collect(job_id, out_dir, targets, progress)

    def _collect(
        self, job_id: str, out_dir: Path, targets: list[str], progress: Progress
    ) -> dict[str, DubFiles]:
        deadline = time.monotonic() + self.timeout_seconds
        wanted = {(lang, kind) for lang in targets for kind in EXPORTS}
        while True:
            status = self.client.dubbing.get_live_status(job_id).data
            if status.status in ("failed", "deleted"):
                (out_dir / JOB_FILE).unlink(missing_ok=True)  # A retry needs a new job.
                raise DubbingError(status.error_message or f"The dubbing job {status.status}.")
            exports = {}
            if status.status in ("completed", "partial_failure"):
                # The default page holds 5 entries, fewer than two languages need.
                items = self.client.dubbing.get_export_status(job_id, limit=100).data.exports
                exports = {(i.target_language, i.export_type): i for i in items}
                settled = {k for k, i in exports.items() if i.status in ("completed", "failed")}
                # After a partial failure, the failed languages never get entries.
                expected = wanted & exports.keys() if status.status == "partial_failure" else wanted
                if expected and expected <= settled:
                    break
            progress(
                0.05 + 0.85 * status.progress / 100,
                status.current_step_label or "Dubbing with Sarvam",
            )
            if time.monotonic() > deadline:
                raise DubbingError(f"Sarvam job {job_id} did not finish in time.")
            self.sleep(self.poll_seconds)

        progress(0.95, "Downloading the dub")
        results = {}
        for lang in targets:
            ready = {
                kind: exports[lang, kind]
                for kind in EXPORTS
                if (lang, kind) in exports and exports[lang, kind].status == "completed"
            }
            if "audio" not in ready:
                continue
            files = {
                kind: self._download(item.download_url, out_dir / lang / EXPORTS[kind])
                for kind, item in ready.items()
            }
            results[lang] = DubFiles(
                audio=files["audio"],
                vocals=files.get("audio_vocals", files["audio"]),
                subtitles=files.get("srt"),
            )
        if not results:
            (out_dir / JOB_FILE).unlink(missing_ok=True)
            raise DubbingError("Sarvam finished, but no language produced audio.")
        return results

    @staticmethod
    def _download(url: str, target: Path) -> Path:
        target.parent.mkdir(parents=True, exist_ok=True)
        # The link is signed, so the API key must not be sent with it.
        with httpx.stream("GET", url, follow_redirects=True, timeout=300) as response:
            response.raise_for_status()
            with target.open("wb") as handle:
                for chunk in response.iter_bytes():
                    handle.write(chunk)
        return target

    def transcribe(self, wav: Path, language: str) -> str:
        """Transcribe up to 30 seconds of speech with Saaras."""
        with wav.open("rb") as handle:
            return self.client.speech_to_text.transcribe(
                file=handle, model="saaras:v3", mode="transcribe", language_code=language
            ).transcript
