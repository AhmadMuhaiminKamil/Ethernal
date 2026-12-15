"""Riwayat audit di folder `riwayat/` pada komputer pengguna (subbab 3.2.6).

Satu audit = satu subfolder `<tahun>-<bulan>-<hari>_<jam><menit>_<proyek>` berisi laporan
Markdown, salinan kode yang sudah diperbaiki, dan ringkasan JSON.
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

from .report import project_slug, report_filename
from .workspace import add_to_zip, zip_directory

SUMMARY_FILE = "ringkasan.json"
FIXED_CODE_DIR = "kode-diperbaiki"
LOG_FILE = "log-proses.json"
_ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{4}_[a-z0-9-]+(?:-\d+)?$")


class HistoryNotFound(LookupError):
    pass


class HistoryStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def _folder_name(self, audited_at: datetime, project_name: str) -> str:
        base = f"{audited_at:%Y-%m-%d_%H%M}_{project_slug(project_name)}"
        name, counter = base, 2
        while (self.root / name).exists():
            name, counter = f"{base}-{counter}", counter + 1
        return name

    def save(
        self,
        project_name: str,
        audited_at: datetime,
        markdown: str,
        fixed_code: Path,
        found: int,
        fixed: int,
        log: dict,
    ) -> str:
        """Menyimpan satu audit yang selesai. Mengembalikan id (nama subfolder)."""
        self.root.mkdir(parents=True, exist_ok=True)
        name = self._folder_name(audited_at, project_name)
        folder = self.root / name
        folder.mkdir()
        (folder / report_filename(project_name)).write_text(markdown, encoding="utf-8")
        shutil.copytree(fixed_code, folder / FIXED_CODE_DIR)
        summary = {
            "projectName": project_name,
            "auditedAt": audited_at.isoformat(timespec="seconds"),
            "foundCount": found,
            "fixedCount": fixed,
        }
        (folder / SUMMARY_FILE).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        (folder / LOG_FILE).write_text(
            json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return name

    def _folder(self, entry_id: str) -> Path:
        folder = self.root / entry_id
        if not _ID_RE.match(entry_id) or not (folder / SUMMARY_FILE).is_file():
            raise HistoryNotFound(entry_id)
        return folder

    def listing(self) -> dict:
        entries = []
        if self.root.is_dir():
            for folder in self.root.iterdir():
                summary_path = folder / SUMMARY_FILE
                if not (_ID_RE.match(folder.name) and summary_path.is_file()):
                    continue
                try:
                    summary = json.loads(summary_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError, OSError:
                    continue
                entries.append(
                    {
                        "id": folder.name,
                        "projectName": str(summary.get("projectName", folder.name)),
                        "folder": f"riwayat/{folder.name}",
                        "auditedAt": str(summary.get("auditedAt", "")),
                        "foundCount": int(summary.get("foundCount", 0)),
                        "fixedCount": int(summary.get("fixedCount", 0)),
                    }
                )
        entries.sort(key=lambda entry: (entry["auditedAt"], entry["id"]), reverse=True)
        return {"directory": os.path.join(str(self.root.resolve()), ""), "entries": entries}

    def delete(self, entry_id: str) -> None:
        shutil.rmtree(self._folder(entry_id))

    def archive(self, entry_id: str) -> bytes:
        return zip_directory(self._folder(entry_id), skip=_is_log)

    def archive_all(self) -> bytes:
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as bundle:
            for entry in self.listing()["entries"]:
                add_to_zip(bundle, self.root / entry["id"], f"{entry['folder']}/", _is_log)
        return buffer.getvalue()


def _is_log(relative: Path) -> bool:
    """Log proses hanya untuk penelitian, tidak ikut diunduh pengguna."""
    return relative.name == LOG_FILE
