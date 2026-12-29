import time

import pytest
from fastapi.testclient import TestClient
from test_pipeline import make_clip

from lipdub.config import Settings
from lipdub.server import create_app


def fake_work(job, folder, progress):
    progress(0.5, "Working")
    if job["name"] == "bad.mp4":
        raise RuntimeError("No face found")
    output = folder / "output" / "hi-IN"
    output.mkdir(parents=True)
    (output / "dubbed.mp4").write_bytes(b"0123456789")
    return [{"language": "hi-IN", "video": "hi-IN/dubbed.mp4"}]


@pytest.fixture
def settings(tmp_path):
    return Settings("key", False, tmp_path / "data", tmp_path / "weights", 5)


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings, fake_work))


@pytest.fixture
def clip(tmp_path):
    return make_clip(tmp_path / "clip.mp4").read_bytes()


def send(client, clip, name="clip.mp4", **changes):
    data = {"targets": ["hi-IN"], "source": "en-IN", "consent": "true", **changes}
    return client.post("/api/jobs", files={"video": (name, clip, "video/mp4")}, data=data)


def wait(client, job_id):
    for _ in range(100):
        job = client.get(f"/api/jobs/{job_id}").json()
        if job["status"] in ("done", "failed"):
            return job
        time.sleep(0.02)
    raise AssertionError("The job did not finish.")


def test_job_runs_and_serves_its_files(client, clip):
    response = send(client, clip)
    assert response.status_code == 201
    job = wait(client, response.json()["id"])
    assert job["status"] == "done"
    url = f"/api/jobs/{job['id']}/files/"
    # Browsers need byte ranges to seek in a video.
    part = client.get(url + "hi-IN/dubbed.mp4", headers={"Range": "bytes=2-4"})
    assert (part.status_code, part.content) == (206, b"234")
    assert client.get(url + "%2E%2E/job.json").status_code == 404
    assert client.get(url + "..%2Fupload.bin").status_code == 404


def test_one_failure_does_not_stop_the_queue(client, clip):
    bad = send(client, clip, name="bad.mp4").json()
    good = send(client, clip).json()
    assert wait(client, bad["id"])["error"] == "No face found"
    assert wait(client, good["id"])["status"] == "done"


@pytest.mark.parametrize(
    "changes",
    [
        {"consent": "false"},
        {"targets": ["xx-IN"]},
        {"source": "hi-IN"},
        {"targets": ["hi-IN", "ta-IN", "te-IN", "bn-IN"]},
        {"register": "rude"},
    ],
)
def test_bad_requests(client, clip, changes):
    assert send(client, clip, **changes).status_code == 400


def test_rejected_uploads_leave_nothing_behind(client, settings, tmp_path):
    long_clip = make_clip(tmp_path / "long.mp4", seconds=6).read_bytes()
    assert send(client, b"not a video").status_code == 400
    assert send(client, long_clip).status_code == 400
    assert not list((settings.data_dir / "jobs").iterdir())


def test_restart_marks_unfinished_jobs(settings, clip):
    client = TestClient(create_app(settings, lambda *args: time.sleep(60)))
    job = send(client, clip).json()
    restarted = TestClient(create_app(settings, fake_work))
    assert "restarted" in restarted.get(f"/api/jobs/{job['id']}").json()["error"]


def test_page_and_config_never_show_the_key(client):
    assert "Lip sync dubbing" in client.get("/").text
    config = client.get("/api/config").json()
    assert config["has_key"] is True
    assert "key" not in [value for value in config.values() if isinstance(value, str)]


def test_failed_job_can_be_retried_and_deleted(settings, clip):
    calls = []

    def flaky(job, folder, progress):
        calls.append(job["id"])
        if len(calls) == 1:
            raise RuntimeError("Lost the connection")
        return []

    client = TestClient(create_app(settings, flaky))
    job = send(client, clip).json()
    url = f"/api/jobs/{job['id']}"
    assert wait(client, job["id"])["status"] == "failed"
    assert client.post(f"{url}/retry").json()["error"] is None
    assert wait(client, job["id"])["status"] == "done"
    assert client.post(f"{url}/retry").status_code == 409

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert not list((settings.data_dir / "jobs").iterdir())


def test_running_job_cannot_be_deleted(settings, clip):
    client = TestClient(create_app(settings, lambda *args: time.sleep(60)))
    job = send(client, clip).json()
    assert client.delete(f"/api/jobs/{job['id']}").status_code == 409


def test_retry_reuses_the_paid_sarvam_job(settings, tmp_path, monkeypatch):
    from lipdub import server

    seen = []
    monkeypatch.setattr(
        server.pipeline, "run", lambda *a, **k: seen.append(k["sarvam_job_id"]) or []
    )
    job = {"upload": "upload.bin", "targets": ["hi-IN"], "source": "auto", "register": "auto"}
    worker = server.Worker(settings)
    worker(job, tmp_path, lambda *args: None)
    (tmp_path / "output" / "sarvam").mkdir(parents=True)
    (tmp_path / "output" / "sarvam" / "sarvam_job_id.txt").write_text("dub_1")
    worker(job, tmp_path, lambda *args: None)
    assert seen == [None, "dub_1"]
