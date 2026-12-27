"""Alur lima tahap audit (Gambar 3.2) dan potret kemajuannya untuk website.

Tahap dijalankan berurutan sesuai bagian proses pada website: seluruh kategori diperiksa agen
(tahap 2), lalu seluruh dugaan dibuktikan (tahap 3), lalu temuan terbukti diperbaiki (tahap 4).
"""

from __future__ import annotations

import json
import logging
import shutil
import threading
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from . import prompts
from .activity import (
    LIVE_TAIL_CHARS,
    MAX_DETAIL_CHARS,
    MAX_OBSERVATION_CHARS,
    ActivityKind,
    shorten,
)
from .agent import AgentResult, Suspicion, investigate
from .categories import CATEGORIES, CATEGORY_COUNT
from .config import REVIEW_COUNT
from .foundry import Forge, PocGroup, PocResult, PocRun
from .history import HistoryStore
from .llm import ChatClient, LlmError, Usage
from .report import build_report_markdown, count_fixed
from .schemas import Activity, Finding, Progress
from .solidity import ProjectIndex
from .static_filter import StaticFilter
from .verification import FixResult, ProofResult, ReviewResult, ask, describe, fix, prove, review
from .workspace import Workspace, export_copy, prepare

logger = logging.getLogger("ethernal.pipeline")


GROUP_TITLES = {
    PocGroup.PROVEN: "PoC succeeded: suspicion proven",
    PocGroup.NOT_PROVEN: "Suspicion not proven, not reported",
    PocGroup.UNVERIFIABLE: "Suspicion could not be verified, not reported",
}


@dataclass
class AuditJob:
    id: str
    project_name: str
    audit_dir: Path
    progress: Progress = field(default_factory=Progress)
    markdown: str | None = None
    fixed_code_dir: Path | None = None
    error: str | None = None
    history_id: str | None = None
    log: dict = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def snapshot(self) -> dict:
        with self.lock:
            return self.progress.to_json(CATEGORY_COUNT)

    def update(self, **changes) -> None:
        with self.lock:
            for key, value in changes.items():
                setattr(self.progress, key, value)

    def set_stage(self, stage: int, status: str, fraction: float = 0.0) -> None:
        with self.lock:
            self.progress.statuses[stage] = status  # type: ignore[assignment]
            self.progress.running_fraction = fraction

    def emit(self, kind: ActivityKind, title: str, detail: str = "") -> None:
        """Menambah satu aktivitas. Teks langsung dikosongkan karena langkahnya sudah selesai."""
        limit = MAX_OBSERVATION_CHARS if kind == "observe" else MAX_DETAIL_CHARS
        with self.lock:
            p = self.progress
            stage = next((s for s, status in p.statuses.items() if status == "running"), 1)
            p.activities.append(
                Activity(len(p.activities) + 1, stage, kind, title, shorten(detail, limit))
            )
            p.live_thought = None

    def stream(self, text: str) -> None:
        """Menerima potongan jawaban LLM; teks kosong menandai permintaan baru."""
        with self.lock:
            current = self.progress.live_thought or "" if text else ""
            self.progress.live_thought = (current + text)[-LIVE_TAIL_CHARS:]


@dataclass
class PipelineDeps:
    forge: Forge
    client: ChatClient
    history: HistoryStore
    cache_dir: Path
    max_agent_steps: int
    usage: Usage | None = None
    review_findings: bool = True


def _write_log(job: AuditJob) -> None:
    (job.audit_dir / "log-proses.json").write_text(
        json.dumps(job.log, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _record(job: AuditJob, section: str, entry: dict) -> None:
    """Menambah satu catatan ke log proses lalu langsung menyimpannya ke disk."""
    job.log[section].append(entry)
    _write_log(job)


def _stage_examine(job: AuditJob, ws: Workspace, deps: PipelineDeps) -> list[Suspicion]:
    job.set_stage(2, "running")
    index = ProjectIndex.build(ws.root, ws.skipped)
    suspicions: list[Suspicion] = []
    for position, category in enumerate(CATEGORIES, start=1):
        job.update(category_current=position, running_fraction=(position - 1) / CATEGORY_COUNT)
        job.emit("group", f"Category {position} of {CATEGORY_COUNT}: {category.name}")
        try:
            result = investigate(category, index, deps.client, deps.max_agent_steps, job.emit)
        except LlmError as error:
            # Satu kategori yang gagal tidak menghentikan audit; kegagalannya tercatat di log.
            logger.warning("Agen kategori %s gagal: %s", category.name, error)
            job.emit("system", "Failed to examine this category", str(error))
            result = AgentResult([], 0, False, [f"galat LLM: {error}"])
        suspicions.extend(result.suspicions)
        _record(
            job,
            "agen",
            {
                "kategori": category.name,
                "langkah": result.steps,
                "selesai": result.concluded,
                "dugaan": [f"{s.file}:{s.line} {s.function}" for s in result.suspicions],
                "ditolak": result.rejected,
                "alat": result.trace,
            },
        )
    confirmed = _confirm(job, index, suspicions)
    job.update(category_current=None)
    job.set_stage(2, "done")
    return confirmed


def _confirm(job: AuditJob, index: ProjectIndex, suspicions: list[Suspicion]) -> list[Suspicion]:
    """Memeriksa ulang kondisi Tabel 3.2 pada kode tanpa LLM; dugaan yang ditolak tidak dibuatkan PoC.

    Hasilnya dicatat pada log proses, tidak ditampilkan sebagai aktivitas di website.
    """
    static = StaticFilter(index)
    confirmed: list[Suspicion] = []
    for s in suspicions:
        passed = static.confirms(s.category.number, s.file, s.line)
        if passed:
            confirmed.append(s)
        _record(
            job,
            "penyaringan",
            {"dugaan": f"{s.category.name} {s.file}:{s.line}", "lolos": passed},
        )
    return confirmed


def _stage_prove(
    job: AuditJob, ws: Workspace, deps: PipelineDeps, suspicions: list[Suspicion]
) -> list[ProofResult]:
    job.set_stage(3, "running")
    proven: list[ProofResult] = []
    for position, suspicion in enumerate(suspicions, start=1):
        job.update(running_fraction=(position - 1) / max(len(suspicions), 1))
        job.emit(
            "group",
            f"Suspicion {position} of {len(suspicions)}: {suspicion.category.name}",
            f"{suspicion.file}:{suspicion.line} {suspicion.function}",
        )
        try:
            proof = prove(suspicion, position, ws, deps.forge, deps.client, job.emit)
        except LlmError as error:
            # Dugaan tanpa PoC masuk kelompok tidak dapat diverifikasi (Tabel 3.4).
            logger.warning("PoC dugaan %d gagal diminta: %s", position, error)
            proof = ProofResult(suspicion, None, PocRun(PocResult.ERROR, f"Galat LLM: {error}"))
        _record(
            job,
            "poc",
            {
                "dugaan": f"{suspicion.category.name} {suspicion.file}:{suspicion.line}",
                "kelompok": str(proof.group),
                "hasil": str(proof.run.result),
                "percobaan": proof.attempts,
                "memakai_kode_proyek": proof.uses_project,
                "keluaran": proof.run.detail[-1500:],
            },
        )
        job.emit("system", GROUP_TITLES[proof.group], proof.run.detail)
        if proof.proven and (not deps.review_findings or _accepted(job, ws, deps, proof)):
            proven.append(proof)
    job.set_stage(3, "done")
    return proven


def _accepted(job: AuditJob, ws: Workspace, deps: PipelineDeps, proof: ProofResult) -> bool:
    """Pemeriksaan ulang oleh LLM; temuan dilaporkan hanya bila semua penilaian menerimanya."""
    s, verdict = proof.suspicion, ReviewResult(True, "")
    for number in range(1, REVIEW_COUNT + 1):
        try:
            verdict = review(proof, ws, deps.client, job.emit)
        except LlmError as error:
            logger.warning("Pemeriksaan temuan gagal diminta: %s", error)
            verdict = ReviewResult(True, "")
        _record(
            job,
            "pemeriksaan",
            {
                "dugaan": f"{s.category.name} {s.file}:{s.line}",
                "penilaian": number,
                "diterima": verdict.accepted,
                "jawaban": verdict.answers,
            },
        )
        if not verdict.accepted:
            break
    title = (
        "Finding confirmed by the reviewer"
        if verdict.accepted
        else "Finding rejected by the reviewer"
    )
    job.emit("system", title, verdict.reason)
    return verdict.accepted


def _stage_fix(
    job: AuditJob, ws: Workspace, deps: PipelineDeps, proven: list[ProofResult]
) -> list[Finding]:
    job.set_stage(4, "running")
    findings: list[Finding] = []
    fixed_so_far: list[int] = []
    for number, proof in enumerate(proven, start=1):
        job.update(running_fraction=(number - 1) / max(len(proven), 1))
        job.emit(
            "group",
            f"Finding {number} of {len(proven)}: {proof.suspicion.category.name}",
            f"{proof.suspicion.file}:{proof.suspicion.line} {proof.suspicion.function}",
        )
        try:
            outcome = fix(proof, number, ws, deps.forge, deps.client, list(fixed_so_far), job.emit)
        except LlmError as error:
            logger.warning("Perbaikan temuan %d gagal diminta: %s", number, error)
            outcome = FixResult(False, 0, "", [f"galat LLM: {error}"])
        if outcome.fixed and outcome.attempts > 0:
            fixed_so_far.append(number)
        _record(
            job,
            "perbaikan",
            {
                "temuan": number,
                "berhasil": outcome.fixed,
                "percobaan": outcome.attempts,
                "catatan": outcome.log,
            },
        )
        if not outcome.fixed:
            job.emit("system", "Fix not successful, the finding is still reported")
        s = proof.suspicion
        findings.append(
            Finding(
                number=number,
                category=s.category.name,
                file=s.file,
                line=s.line,
                reason=s.reason,
                fix_status="fixed" if outcome.fixed else "fix-failed",
                poc_code=proof.poc_code or "",
                patch=outcome.patch,
            )
        )
    job.set_stage(4, "done")
    return findings


def _stage_report(
    job: AuditJob,
    ws: Workspace,
    deps: PipelineDeps,
    proven: list[ProofResult],
    findings: list[Finding],
) -> None:
    job.set_stage(5, "running")
    for proof, finding in zip(proven, findings, strict=True):
        try:
            reason = ask(
                deps.client,
                prompts.EXPLAIN_SYSTEM,
                prompts.explain_task(describe(proof.suspicion), proof.run.detail),
                job.emit,
            ).strip()
        except Exception:  # alasan dari agen tetap dipakai bila penulisan ulang gagal
            reason = ""
        finding.reason = reason or finding.reason
        job.emit("act", f"Write the explanation for finding {finding.number}", finding.reason)
    job.markdown = build_report_markdown(job.project_name, findings)
    fixed_dir = job.audit_dir / "kode-diperbaiki"
    export_copy(ws, fixed_dir)
    job.fixed_code_dir = fixed_dir
    if deps.usage is not None:
        job.log["token"] = vars(deps.usage)
    job.emit("system", "Report completed")
    job.log["aktivitas"] = [activity.to_json() for activity in job.progress.activities]
    _write_log(job)
    job.history_id = deps.history.save(
        job.project_name,
        datetime.now().astimezone(),
        job.markdown,
        fixed_dir,
        len(findings),
        count_fixed(findings),
        job.log,
    )
    job.set_stage(5, "done")
    job.update(findings=findings, outcome="completed", running_fraction=0.0)


def run_audit(job: AuditJob, archive: bytes, deps: PipelineDeps) -> None:
    job.log = {
        "proyek": job.project_name,
        "prapemrosesan": [],
        "agen": [],
        "penyaringan": [],
        "poc": [],
        "pemeriksaan": [],
        "perbaikan": [],
    }
    try:
        job.set_stage(1, "running")
        if hasattr(deps.client, "on_text"):
            deps.client.on_text = job.stream  # type: ignore[attr-defined]
        job.emit("system", "Prepare the project, install libraries, and run the initial build")
        ws, build, install_log = prepare(archive, job.audit_dir, deps.forge, deps.cache_dir)
        job.log["prapemrosesan"] = install_log + [build.message[-2000:]]
        if not build.ok:
            job.emit("system", "Build failed, audit stopped")
            job.set_stage(1, "failed")
            job.update(outcome="compile-failed", compile_error=build.message or "Kompilasi gagal.")
            _write_log(job)
            return
        job.emit("system", "Build successful")
        job.set_stage(1, "done")
        suspicions = _stage_examine(job, ws, deps)
        proven = _stage_prove(job, ws, deps, suspicions)
        findings = _stage_fix(job, ws, deps, proven)
        _stage_report(job, ws, deps, proven, findings)
    except Exception as error:
        logger.exception("Audit %s gagal", job.id)
        job.error = str(error) or error.__class__.__name__
        job.log["galat"] = traceback.format_exc()
        _write_log(job)
    finally:
        # Salinan kerja dihapus setelah audit berakhir; bila berhenti karena galat, salinan
        # dibiarkan agar penyebabnya dapat diperiksa.
        if job.progress.outcome != "running":
            for name in ("original", "workspace"):
                shutil.rmtree(job.audit_dir / name, ignore_errors=True)
