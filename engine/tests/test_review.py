"""Pemeriksaan ulang temuan: menolak hanya dengan keputusan yang jelas, dan hemat permintaan."""

import json
from pathlib import Path

from ethernal_engine import prompts
from ethernal_engine.config import Settings
from ethernal_engine.history import HistoryStore
from ethernal_engine.pipeline import AuditJob, PipelineDeps, run_audit
from ethernal_engine.verification import parse_review

from .fakes import VULNERABLE_TOKEN, FakeClient, FakeForge, project_zip


class Reviewer(FakeClient):
    def __init__(self, *decisions: str) -> None:
        super().__init__()
        self.decisions = list(decisions)

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        if messages[0]["content"] == prompts.REVIEW_SYSTEM:
            self.calls.append("review")
            body = json.dumps(
                {"keputusan": self.decisions.pop(0), "alasan": "Penjelasan pemeriksa."}
            )
            return {"role": "assistant", "content": f"```json\n{body}\n```"}
        return super().chat(messages, tools)


def audit(tmp_path: Path, client: FakeClient, review: bool) -> AuditJob:
    (tmp_path / "cache").mkdir()
    job = AuditJob(id="1", project_name="token-uji", audit_dir=tmp_path / "audit")
    history = HistoryStore(tmp_path / "riwayat")
    deps = PipelineDeps(FakeForge(), client, history, tmp_path / "cache", 6, None, review)
    run_audit(job, project_zip({"src/Token.sol": VULNERABLE_TOKEN}), deps)
    assert job.error is None
    return job


def test_rejected_finding_is_not_fixed_or_reported(tmp_path: Path) -> None:
    client = Reviewer("tolak")
    job = audit(tmp_path, client, True)
    assert job.progress.findings == [] and "fix" not in client.calls
    assert client.calls.count("review") == 1
    assert job.log["pemeriksaan"][0]["diterima"] is False


def test_second_review_can_still_reject(tmp_path: Path) -> None:
    client = Reviewer("terima", "tolak")
    job = audit(tmp_path, client, True)
    assert job.progress.findings == [] and "fix" not in client.calls
    assert [x["diterima"] for x in job.log["pemeriksaan"]] == [True, False]


def test_finding_is_reported_when_both_reviews_accept(tmp_path: Path) -> None:
    client = Reviewer("terima", "terima")
    job = audit(tmp_path, client, True)
    assert len(job.progress.findings or []) == 1 and client.calls.count("review") == 2
    assert "explain" in client.calls


def test_review_is_on_by_default(monkeypatch) -> None:
    monkeypatch.delenv("ETHERNAL_REVIEW_FINDINGS", raising=False)
    assert Settings.from_env().review_findings


def test_review_can_be_turned_off(tmp_path: Path) -> None:
    client = Reviewer("tolak")
    job = audit(tmp_path, client, False)
    assert len(job.progress.findings or []) == 1 and "review" not in client.calls


def test_unreadable_review_keeps_the_finding() -> None:
    assert parse_review("maaf").accepted
    assert parse_review('{"alasan": "tanpa keputusan"}').accepted
    assert not parse_review('```json\n{"keputusan": "Tolak"}\n```').accepted
