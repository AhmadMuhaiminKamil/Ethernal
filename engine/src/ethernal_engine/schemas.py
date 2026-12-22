"""Bentuk data yang dikirim ke website. Kunci JSON memakai camelCase."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .activity import ActivityKind

StageStatus = Literal["waiting", "running", "done", "failed"]
Outcome = Literal["running", "completed", "compile-failed"]
FixStatus = Literal["fixed", "fix-failed"]

# Bobot tahap sama dengan web/src/features/audit/constants/stages.ts (jumlah 100).
STAGE_WEIGHTS = {1: 15, 2: 50, 3: 15, 4: 15, 5: 5}
STAGE_NAMES = {
    1: "Prapemrosesan proyek",
    2: "Pemeriksaan kode oleh agen",
    3: "Pembuktian dugaan dengan PoC",
    4: "Perbaikan kode",
    5: "Penyusunan laporan",
}


@dataclass
class Finding:
    number: int
    category: str
    file: str
    line: int
    reason: str
    fix_status: FixStatus
    poc_code: str
    patch: str

    def to_json(self) -> dict:
        return {
            "number": self.number,
            "category": self.category,
            "location": {"file": self.file, "line": self.line},
            "reason": self.reason,
            "fixStatus": self.fix_status,
            "pocCode": self.poc_code,
            "patch": self.patch,
        }


@dataclass(frozen=True)
class Activity:
    """Satu langkah yang tampil pada daftar aktivitas website."""

    id: int
    stage: int
    kind: ActivityKind
    title: str
    detail: str

    def to_json(self) -> dict:
        return {
            "id": self.id,
            "stage": self.stage,
            "kind": self.kind,
            "title": self.title,
            "detail": self.detail or None,
        }


@dataclass
class Progress:
    """Keadaan audit yang dapat berubah; potretnya dikirim lewat GET /audits/{id}."""

    statuses: dict[int, StageStatus] = field(
        default_factory=lambda: {stage: "waiting" for stage in STAGE_WEIGHTS}
    )
    running_fraction: float = 0.0
    category_current: int | None = None
    outcome: Outcome = "running"
    compile_error: str | None = None
    findings: list[Finding] | None = None
    activities: list[Activity] = field(default_factory=list)
    live_thought: str | None = None  # None bila tidak ada permintaan LLM yang sedang berjalan

    def percent(self) -> int:
        total = 0.0
        for stage, weight in STAGE_WEIGHTS.items():
            status = self.statuses[stage]
            if status == "done":
                total += weight
            elif status == "running":
                total += weight * min(max(self.running_fraction, 0.0), 1.0)
        return round(total)

    def to_json(self, category_total: int) -> dict:
        category = None
        if self.statuses[2] == "running" and self.category_current is not None:
            category = {"current": self.category_current, "total": category_total}
        report = None
        if self.outcome == "completed" and self.findings is not None:
            report = {"findings": [finding.to_json() for finding in self.findings]}
        return {
            "stages": [{"id": s, "status": self.statuses[s]} for s in STAGE_WEIGHTS],
            "progressPercent": self.percent(),
            "categoryProgress": category,
            "outcome": self.outcome,
            "compileError": self.compile_error,
            "report": report,
            "activities": [activity.to_json() for activity in self.activities],
            "liveThought": self.live_thought if self.outcome == "running" else None,
        }
