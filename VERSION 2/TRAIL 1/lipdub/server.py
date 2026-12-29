"""Web app and JSON API. Start with: uvicorn lipdub.server:app"""

import shutil
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from . import media, pipeline
from .config import Settings, load_settings
from .jobs import JobStore
from .languages import REGISTERS, SOURCE_LANGUAGES, TARGET_LANGUAGES, check_languages
from .sarvam import JOB_FILE, SarvamDubber

WEB = Path(__file__).parent.parent / "web"
MAX_BYTES = 300 * 1024 * 1024
MAX_TARGETS = 3
# Sarvam's pay-as-you-go price, before GST: https://docs.sarvam.ai/api/pricing
RUPEES_PER_MINUTE = 40


class Worker:
    """Keeps the lip sync models loaded between jobs."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.lipsync = None

    def __call__(self, job: dict, folder: Path, progress) -> list[dict]:
        dubber = SarvamDubber(self.settings.sarvam_api_key)
        if self.settings.lipsync and self.lipsync is None:
            progress(0.0, "Loading the lip sync models")
            from .lipsync import LipSync

            self.lipsync = LipSync(self.settings.weights_dir)
        # A retry picks up the Sarvam job it already paid for.
        saved = folder / "output" / "sarvam" / JOB_FILE
        results = pipeline.run(
            folder / job["upload"],
            folder / "output",
            job["targets"],
            dubber,
            self.lipsync,
            source_language=job["source"],
            register=job["register"],
            max_seconds=self.settings.max_seconds,
            sarvam_job_id=saved.read_text().strip() if saved.exists() else None,
            progress=progress,
        )
        return [result.as_dict() for result in results]


def create_app(settings: Settings | None = None, worker=None) -> FastAPI:
    settings = settings or load_settings()
    store = JobStore(settings.data_dir / "jobs", worker or Worker(settings))
    app = FastAPI(title="Lip sync dubbing")

    @app.get("/")
    def home():
        return FileResponse(WEB / "index.html")

    @app.get("/api/config")
    def config():
        return {
            "sources": SOURCE_LANGUAGES,
            "targets": TARGET_LANGUAGES,
            "registers": REGISTERS,
            "max_seconds": settings.max_seconds,
            "max_targets": MAX_TARGETS,
            "rupees_per_minute": RUPEES_PER_MINUTE,
            "has_key": bool(settings.sarvam_api_key),
            "lipsync": settings.lipsync,
        }

    @app.post("/api/jobs", status_code=201)
    def create_job(
        video: Annotated[UploadFile, File()],
        targets: Annotated[list[str], Form()],
        source: Annotated[str, Form()] = "auto",
        register: Annotated[str, Form()] = "modern-colloquial",
        consent: Annotated[bool, Form()] = False,
    ):
        if not consent:
            raise HTTPException(400, "Confirm that the speaker agreed to this dub.")
        if register not in REGISTERS:
            raise HTTPException(400, "Unknown speaking style.")
        if len(targets) > MAX_TARGETS:
            raise HTTPException(400, f"Choose up to {MAX_TARGETS} languages at a time.")
        try:
            check_languages(source, targets)
        except ValueError as error:
            raise HTTPException(400, str(error)) from error

        job_id = store.new_id()
        folder = store.path(job_id)
        upload = folder / "upload.bin"
        try:
            with upload.open("wb") as handle:
                size = 0
                while chunk := video.file.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise HTTPException(413, "This file is larger than 300 MB.")
                    handle.write(chunk)
            info = media.probe(upload)
            if not info.width or not info.has_audio:
                raise HTTPException(400, "The file needs both a picture and sound.")
            if info.duration > settings.max_seconds:
                raise HTTPException(
                    400, f"The video is longer than {settings.max_seconds:.0f} seconds."
                )
        except media.MediaError as error:
            shutil.rmtree(folder)
            raise HTTPException(400, "This file is not a video we can read.") from error
        except HTTPException:
            shutil.rmtree(folder)
            raise
        return store.add(
            job_id,
            name=Path(video.filename or "video").name,
            upload=upload.name,
            targets=targets,
            source=source,
            register=register,
            seconds=round(info.duration, 1),
        )

    @app.get("/api/jobs")
    def list_jobs():
        return store.recent()

    @app.get("/api/jobs/{job_id}")
    def get_job(job_id: str):
        job = store.get(job_id)
        if not job:
            raise HTTPException(404, "No such job.")
        return job

    @app.post("/api/jobs/{job_id}/retry")
    def retry_job(job_id: str):
        if not store.get(job_id):
            raise HTTPException(404, "No such job.")
        job = store.retry(job_id)
        if not job:
            raise HTTPException(409, "Only a failed job can be tried again.")
        return job

    @app.delete("/api/jobs/{job_id}", status_code=204)
    def delete_job(job_id: str):
        if not store.get(job_id):
            raise HTTPException(404, "No such job.")
        if not store.delete(job_id):
            raise HTTPException(409, "Wait for this job to finish before deleting it.")

    @app.get("/api/jobs/{job_id}/files/{name:path}")
    def get_file(job_id: str, name: str, download: bool = False):
        if not store.get(job_id):
            raise HTTPException(404, "No such job.")
        root = (store.path(job_id) / "output").resolve()
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise HTTPException(404, "No such file.")
        filename = name.replace("/", "_") if download else None
        return FileResponse(path, filename=filename)

    return app


def __getattr__(name: str):
    # `uvicorn lipdub.server:app` builds the app. Importing this module does not.
    if name == "app":
        globals()["app"] = create_app()
        return globals()["app"]
    raise AttributeError(name)
