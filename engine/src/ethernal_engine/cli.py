"""Perintah mesin: `serve` menjalankan server untuk website, `audit` mengaudit satu folder.

Contoh:
    uv run ethernal-engine serve
    uv run ethernal-engine audit path/ke/proyek --nama token-uji
"""

from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
import uuid
from pathlib import Path

from .api import create_app
from .config import Settings
from .foundry import Forge
from .history import HistoryStore
from .llm import DeepSeekClient
from .pipeline import AuditJob, PipelineDeps, run_audit
from .workspace import zip_directory


def precheck(settings: Settings) -> str | None:
    if not settings.deepseek_api_key:
        return "DEEPSEEK_API_KEY belum diatur pada engine/.env."
    if shutil.which(settings.forge_bin) is None and not Path(settings.forge_bin).is_file():
        return f"Foundry (forge) tidak ditemukan: {settings.forge_bin}. Pasang Foundry lebih dulu."
    if shutil.which("git") is None:
        return "git tidak ditemukan. git dibutuhkan untuk mengunduh forge-std."
    return None


def make_deps(settings: Settings) -> PipelineDeps:
    client = DeepSeekClient(
        api_key=settings.deepseek_api_key,
        model=settings.deepseek_model,
        base_url=settings.deepseek_base_url,
        reasoning_effort=settings.reasoning_effort,
        thinking_fallback=settings.thinking_fallback,
    )
    return PipelineDeps(
        forge=Forge(settings.forge_bin, settings.command_timeout_s),
        client=client,
        history=HistoryStore(settings.history_dir),
        cache_dir=settings.cache_dir,
        max_agent_steps=settings.max_agent_steps,
        usage=client.usage,
        review_findings=settings.review_findings,
    )


def build_app(settings: Settings | None = None):
    settings = settings or Settings.from_env()
    return create_app(
        work_dir=settings.work_dir,
        history=HistoryStore(settings.history_dir),
        deps_factory=lambda: make_deps(settings),
        precheck=lambda: precheck(settings),
    )


# Folder hasil build dan pustaka terpasang tidak ikut diaudit (sama seperti unggahan website).
_NOT_UPLOADED = {"node_modules", ".git", "out", "cache", "artifacts"}


def zip_folder(folder: Path) -> bytes:
    """Membungkus folder seperti website: `<nama-folder>/...`."""
    return zip_directory(
        folder,
        prefix=f"{folder.name}/",
        skip=lambda relative: bool(set(relative.parts) & _NOT_UPLOADED),
    )


def audit_command(folder: Path, name: str | None, settings: Settings) -> int:
    problem = precheck(settings)
    if problem:
        print(problem, file=sys.stderr)
        return 2
    job = AuditJob(
        id=uuid.uuid4().hex[:12],
        project_name=name or folder.name,
        audit_dir=settings.work_dir / uuid.uuid4().hex[:12],
    )
    run_audit(job, zip_folder(folder), make_deps(settings))
    snapshot = job.snapshot()
    if job.error:
        print(f"Galat: {job.error}", file=sys.stderr)
        return 1
    if snapshot["outcome"] == "compile-failed":
        print(f"Kompilasi gagal:\n{snapshot['compileError']}", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {"riwayat": job.history_id, "temuan": snapshot["report"]["findings"]},
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ethernal-engine")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("serve", help="Menjalankan server mesin untuk website")
    audit = sub.add_parser("audit", help="Mengaudit satu folder proyek dari terminal")
    audit.add_argument("folder", type=Path)
    audit.add_argument("--nama", default=None, help="Nama proyek pada laporan")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    settings = Settings.from_env()
    if args.command == "serve":
        import uvicorn

        problem = precheck(settings)
        if problem:
            logging.warning("Mesin belum siap: %s", problem)
        uvicorn.run(build_app(settings), host=settings.host, port=settings.port)
        return 0
    return audit_command(args.folder.resolve(), args.nama, settings)


if __name__ == "__main__":
    raise SystemExit(main())
