"""A small job queue: one worker thread, with every job saved to disk."""

import json
import queue
import shutil
import threading
import time
import traceback
import uuid
from collections.abc import Callable
from pathlib import Path

ACTIVE = ("queued", "running")


class JobStore:
    """Runs one job at a time, because the lip sync models fill the GPU."""

    def __init__(self, folder: Path, work: Callable[[dict, Path, Callable], list[dict]]):
        self.folder = folder
        self.work = work
        self.lock = threading.Lock()
        self.queue: queue.Queue[str] = queue.Queue()
        self.jobs: dict[str, dict] = {}
        folder.mkdir(parents=True, exist_ok=True)
        for path in folder.glob("*/job.json"):
            job = json.loads(path.read_text(encoding="utf-8"))
            if job["status"] in ACTIVE:
                job.update(status="failed", error="The server restarted during this job.")
            self.jobs[job["id"]] = job
        threading.Thread(target=self._loop, daemon=True).start()

    def path(self, job_id: str) -> Path:
        return self.folder / job_id

    def new_id(self) -> str:
        job_id = uuid.uuid4().hex
        self.path(job_id).mkdir()
        return job_id

    def add(self, job_id: str, **details) -> dict:
        job = {
            "id": job_id, "status": "queued", "progress": 0.0, "message": "Waiting to start",
            "created": time.time(), "results": [], "error": None, **details,
        }  # fmt: skip
        with self.lock:
            self.jobs[job_id] = job
            self._save(job)
        self.queue.put(job_id)
        return dict(job)

    def get(self, job_id: str) -> dict | None:
        with self.lock:
            job = self.jobs.get(job_id)
            return dict(job) if job else None

    def recent(self, count: int = 20) -> list[dict]:
        with self.lock:
            jobs = sorted(self.jobs.values(), key=lambda job: job["created"], reverse=True)
            return [dict(job) for job in jobs[:count]]

    def retry(self, job_id: str) -> dict | None:
        """Queue a failed job again. None when it is not a failed job."""
        with self.lock:
            job = self.jobs.get(job_id)
            if not job or job["status"] != "failed":
                return None
            job.update(status="queued", progress=0.0, message="Waiting to start", error=None)
            self._save(job)
            copy = dict(job)
        self.queue.put(job_id)
        return copy

    def delete(self, job_id: str) -> bool:
        """Remove a finished or failed job with all its files. False while it is active."""
        with self.lock:
            job = self.jobs.get(job_id)
            if not job or job["status"] in ACTIVE:
                return False
            del self.jobs[job_id]
            shutil.rmtree(self.path(job_id), ignore_errors=True)
        return True

    def _update(self, job_id: str, **changes) -> None:
        with self.lock:
            self.jobs[job_id].update(changes)
            self._save(self.jobs[job_id])

    def _save(self, job: dict) -> None:
        path = self.path(job["id"]) / "job.json"
        partial = path.with_suffix(".tmp")
        partial.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
        partial.replace(path)

    def _loop(self) -> None:
        while True:
            job_id = self.queue.get()
            self._update(job_id, status="running", message="Starting")

            def progress(fraction: float, message: str, job_id: str = job_id) -> None:
                self._update(job_id, progress=round(fraction, 3), message=message)

            try:
                results = self.work(self.get(job_id), self.path(job_id), progress)
                self._update(job_id, status="done", progress=1.0, message="Done", results=results)
            except Exception as error:  # One bad video must not stop the queue.
                traceback.print_exc()
                self._update(job_id, status="failed", error=str(error) or type(error).__name__)
