"""Runs the real Sarvam SDK against a fake server, so requests are checked too."""

import json

import httpx
import pytest
from pydantic import ValidationError
from sarvamai import SarvamAI

from lipdub import sarvam
from lipdub.sarvam import DubbingError, SarvamDubber


class FakeSarvam:
    def __init__(self, statuses, exports, create_status=200, start_data=None):
        self.statuses = list(statuses)
        self.exports = exports
        self.create_status = create_status
        self.start_data = start_data or {"job_id": "dub_1", "status": "queued"}
        self.requests = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        if request.url.host == "files.test":
            return httpx.Response(200, content=path.encode())
        if request.method == "PUT":
            request.read()
            return httpx.Response(201)
        if path.endswith("/start"):
            data = self.start_data
        elif path.endswith("/live-status"):
            status = self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]
            data = {"job_id": "dub_1", "progress": 50, "error_message": None, **status}
        elif path.endswith("/export-status"):
            data = {"exports": self.exports}
        else:
            if self.create_status != 200:
                return httpx.Response(self.create_status, json={"error": {"message": "no"}})
            data = {
                "job_id": "dub_1", "upload_url": "https://upload.test/x?sig=1",
                "processing_started": False, "voice_cloning": True,
            }  # fmt: skip
        return httpx.Response(200, json={"status": "success", "message": "ok", "data": data})


def export(lang, kind, status="completed"):
    return {
        "id": f"{lang}-{kind}", "export_type": kind, "target_language": lang, "status": status,
        "is_stale": False, "download_url": f"https://files.test/{lang}/{kind}",
    }  # fmt: skip


def all_exports(*langs):
    return [export(lang, kind) for lang in langs for kind in sarvam.EXPORTS]


@pytest.fixture
def video(tmp_path):
    path = tmp_path / "clip.mp4"
    path.write_bytes(b"video bytes")
    return path


def make(fake, monkeypatch):
    http = httpx.Client(transport=httpx.MockTransport(fake))
    monkeypatch.setattr(
        sarvam.httpx, "stream", lambda method, url, **kwargs: http.stream(method, url)
    )
    client = SarvamAI(api_subscription_key="secret", httpx_client=http)
    return SarvamDubber("secret", client=client, sleep=lambda seconds: None)


def test_dub_uploads_waits_and_downloads(video, tmp_path, monkeypatch):
    fake = FakeSarvam(
        [{"status": "in_progress"}, {"status": "completed"}], all_exports("hi-IN", "ta-IN")
    )
    result = make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN", "ta-IN"], "en-IN")

    assert set(result) == {"hi-IN", "ta-IN"}
    assert result["ta-IN"].vocals.read_bytes() == b"/ta-IN/audio_vocals"
    assert result["hi-IN"].subtitles.name == "subtitles.srt"
    assert (tmp_path / "out" / "sarvam_job_id.txt").read_text() == "dub_1"

    body = json.loads(fake.requests[0].content)
    assert body["src_lang"] == "en-IN"
    assert body["target_langs"] == ["hi-IN", "ta-IN"]
    assert body["export_options"] == ["audio", "audio_vocals", "srt"]
    upload = next(r for r in fake.requests if r.method == "PUT")
    assert upload.headers["x-ms-blob-type"] == "BlockBlob"
    # Signed storage links must never receive the key.
    for request in fake.requests:
        if request.url.host in ("upload.test", "files.test"):
            assert "secret" not in str(request.headers)


def test_submitted_start_response_without_job_id_continues_with_created_id(
    video, tmp_path, monkeypatch
):
    fake = FakeSarvam(
        [{"status": "completed"}],
        all_exports("hi-IN"),
        start_data={"project_id": "project_1", "task_submitted": True},
    )
    result = make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN"], "en-IN")

    assert set(result) == {"hi-IN"}
    assert (tmp_path / "out" / "sarvam_job_id.txt").read_text() == "dub_1"


def test_unaccepted_start_response_validation_is_not_suppressed(video, tmp_path, monkeypatch):
    fake = FakeSarvam(
        [{"status": "completed"}],
        all_exports("hi-IN"),
        start_data={"project_id": "project_1", "task_submitted": False},
    )

    with pytest.raises(ValidationError):
        make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN"], "en-IN")
    assert (tmp_path / "out" / "sarvam_job_id.txt").read_text() == "dub_1"


def test_waits_for_every_export(video, tmp_path, monkeypatch):
    fake = FakeSarvam([{"status": "completed"}], [])
    dubber = make(fake, monkeypatch)
    polls = []

    def sleep(seconds):
        polls.append(seconds)
        # Nothing at first, then one file still in progress, then everything.
        fake.exports = all_exports("hi-IN")
        if len(polls) == 1:
            fake.exports[0]["status"] = "in_progress"

    dubber.sleep = sleep
    assert "hi-IN" in dubber.dub(video, tmp_path / "out", ["hi-IN"])
    assert len(polls) == 2


def test_partial_failure_keeps_the_good_language(video, tmp_path, monkeypatch):
    fake = FakeSarvam([{"status": "partial_failure"}], all_exports("hi-IN"))
    result = make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN", "ta-IN"])
    assert set(result) == {"hi-IN"}


def test_failed_job_reports_the_reason(video, tmp_path, monkeypatch):
    fake = FakeSarvam([{"status": "failed", "error_message": "No audible speech"}], [])
    with pytest.raises(DubbingError, match="No audible speech"):
        make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN"])


def test_bad_key_is_explained(video, tmp_path, monkeypatch):
    fake = FakeSarvam([], [], create_status=403)
    with pytest.raises(DubbingError, match="SARVAM_API_KEY"):
        make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN"])


def test_missing_key():
    with pytest.raises(DubbingError, match="not set"):
        SarvamDubber("")


@pytest.mark.parametrize(
    ("source", "targets"),
    [("auto", []), ("auto", ["od-IN"]), ("hi-IN", ["hi-IN"]), ("auto", ["hi-IN", "hi-IN"])],
)
def test_bad_languages_never_reach_the_api(source, targets, video, tmp_path, monkeypatch):
    fake = FakeSarvam([], [])
    with pytest.raises(ValueError):
        make(fake, monkeypatch).dub(video, tmp_path / "out", targets, source)
    assert not fake.requests


def test_failed_job_is_not_resumed(video, tmp_path, monkeypatch):
    fake = FakeSarvam([{"status": "failed", "error_message": "bad audio"}], [])
    with pytest.raises(DubbingError, match="bad audio"):
        make(fake, monkeypatch).dub(video, tmp_path / "out", ["hi-IN"], "en-IN")
    assert not (tmp_path / "out" / "sarvam_job_id.txt").exists()
