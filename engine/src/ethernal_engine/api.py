"""Server HTTP mesin audit sesuai docs/api-contract.md."""

from __future__ import annotations

import shutil
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response

from .history import HistoryNotFound, HistoryStore
from .pipeline import AuditJob, PipelineDeps, run_audit
from .report import fixed_code_filename, report_filename
from .workspace import UploadError, extract_project, zip_directory

MAX_UPLOAD_BYTES = 200 * 1024 * 1024


class ApiError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def _attachment(data: bytes, media_type: str, filename: str) -> Response:
    disposition = f"attachment; filename=\"{filename}\"; filename*=UTF-8''{quote(filename)}"
    return Response(data, media_type=media_type, headers={"Content-Disposition": disposition})


def create_app(
    work_dir: Path,
    history: HistoryStore,
    deps_factory: Callable[[], PipelineDeps],
    precheck: Callable[[], str | None] = lambda: None,
    max_workers: int = 1,
) -> FastAPI:
    """`deps_factory` membuat dependensi per audit; `precheck` mengembalikan pesan bila mesin belum siap."""
    app = FastAPI(title="Ethernal Engine")
    # Satu audit dijalankan pada satu waktu agar pemakaian token LLM dan CPU tetap terkendali.
    executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="audit")
    jobs: dict[str, AuditJob] = {}
    app.state.jobs = jobs
    app.state.executor = executor

    @app.exception_handler(ApiError)
    async def _api_error(_: Request, error: ApiError) -> JSONResponse:
        return JSONResponse({"message": error.message}, status_code=error.status)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, error: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            {"message": "Permintaan tidak lengkap: projectName dan project wajib diisi."},
            status_code=400,
        )

    def job_or_404(audit_id: str) -> AuditJob:
        job = jobs.get(audit_id)
        if job is None:
            raise ApiError(404, "Audit tidak ditemukan.")
        return job

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "ready": precheck() is None, "message": precheck()}

    @app.post("/audits", status_code=201)
    async def create_audit(projectName: str = Form(...), project: UploadFile = File(...)) -> dict:  # noqa: N803
        problem = precheck()
        if problem:
            raise ApiError(503, problem)
        archive = await project.read(MAX_UPLOAD_BYTES + 1)
        if len(archive) > MAX_UPLOAD_BYTES:
            raise ApiError(413, "Arsip proyek melebihi 200 MB.")
        audit_id = uuid.uuid4().hex[:12]
        audit_dir = work_dir / audit_id
        try:
            extract_project(
                archive, audit_dir / "check"
            )  # validasi awal agar galat langsung terlihat
        except UploadError as error:
            raise ApiError(400, str(error)) from error
        finally:
            shutil.rmtree(audit_dir / "check", ignore_errors=True)
        job = AuditJob(
            id=audit_id, project_name=projectName.strip() or "proyek", audit_dir=audit_dir
        )
        job.set_stage(1, "running")
        jobs[audit_id] = job
        executor.submit(run_audit, job, archive, deps_factory())
        return {"id": audit_id}

    @app.get("/audits/{audit_id}")
    def get_audit(audit_id: str) -> dict:
        job = job_or_404(audit_id)
        if job.error:
            raise ApiError(500, f"Audit berhenti karena galat: {job.error}")
        return job.snapshot()

    @app.get("/audits/{audit_id}/report")
    def get_report(audit_id: str) -> Response:
        job = job_or_404(audit_id)
        if job.markdown is None:
            raise ApiError(409, "Laporan belum tersedia.")
        return _attachment(
            job.markdown.encode("utf-8"),
            "text/markdown; charset=utf-8",
            report_filename(job.project_name),
        )

    @app.get("/audits/{audit_id}/fixed-code")
    def get_fixed_code(audit_id: str) -> Response:
        job = job_or_404(audit_id)
        if job.fixed_code_dir is None or not job.fixed_code_dir.is_dir():
            raise ApiError(409, "Kode yang sudah diperbaiki belum tersedia.")
        return _attachment(
            zip_directory(job.fixed_code_dir),
            "application/zip",
            fixed_code_filename(job.project_name),
        )

    @app.get("/history")
    def list_history() -> dict:
        return history.listing()

    @app.get("/history/archive")
    def archive_history() -> Response:
        return _attachment(history.archive_all(), "application/zip", "riwayat-ethernal.zip")

    @app.get("/history/{entry_id}/archive")
    def archive_entry(entry_id: str) -> Response:
        try:
            return _attachment(history.archive(entry_id), "application/zip", f"{entry_id}.zip")
        except HistoryNotFound as error:
            raise ApiError(404, "Audit tidak ditemukan pada riwayat.") from error

    @app.delete("/history/{entry_id}", status_code=204)
    def delete_entry(entry_id: str) -> Response:
        try:
            history.delete(entry_id)
        except HistoryNotFound as error:
            raise ApiError(404, "Audit tidak ditemukan pada riwayat.") from error
        return Response(status_code=204)

    return app
