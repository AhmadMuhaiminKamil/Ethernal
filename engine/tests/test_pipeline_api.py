import io
import time
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

from ethernal_engine.agent import NO_CANDIDATES
from ethernal_engine.api import create_app
from ethernal_engine.history import HistoryStore
from ethernal_engine.pipeline import AuditJob, PipelineDeps, run_audit
from ethernal_engine.static_filter import StaticFilter

from .fakes import VULNERABLE_TOKEN, FakeClient, FakeForge, fake_forge_std, project_zip

ARCHIVE = project_zip({"src/Token.sol": VULNERABLE_TOKEN, "foundry.toml": "[profile.default]\n"})


def make_deps(
    tmp_path: Path, client: FakeClient | None = None, forge: FakeForge | None = None
) -> PipelineDeps:
    fake_forge_std(tmp_path / "cache")
    return PipelineDeps(
        forge=forge or FakeForge(),
        client=client or FakeClient(),
        history=HistoryStore(tmp_path / "riwayat"),
        cache_dir=tmp_path / "cache",
        max_agent_steps=5,
    )


def test_pipeline_proves_fixes_and_saves_history(tmp_path: Path) -> None:
    client = FakeClient()
    deps = make_deps(tmp_path, client)
    job = AuditJob(id="a1", project_name="token-uji", audit_dir=tmp_path / "work" / "a1")
    run_audit(job, ARCHIVE, deps)

    assert job.error is None
    snapshot = job.snapshot()
    assert snapshot["outcome"] == "completed"
    assert snapshot["progressPercent"] == 100
    assert [s["status"] for s in snapshot["stages"]] == ["done"] * 5
    [finding] = snapshot["report"]["findings"]
    assert finding["category"] == "Unauthorized Transfer"
    assert finding["location"] == {"file": "src/Token.sol", "line": 9}
    assert finding["fixStatus"] == "fixed"
    assert "+        require(from == msg.sender" in finding["patch"]
    assert finding["reason"].startswith("Fungsi `transferFrom`")

    assert job.fixed_code_dir is not None
    fixed = (job.fixed_code_dir / "src" / "Token.sol").read_text(encoding="utf-8")
    assert "require(from == msg.sender" in fixed
    assert not (job.fixed_code_dir / "lib").exists()  # lib/ hanya berisi forge-std buatan mesin
    assert not (job.fixed_code_dir / "test").exists()
    entries = deps.history.listing()["entries"]
    assert entries[0]["foundCount"] == 1 and entries[0]["fixedCount"] == 1
    # Hanya 2 kategori yang punya kandidat (Price Manipulation by AMM, Unauthorized Transfer),
    # masing-masing 2 putaran; 8 kategori lain dilewati tanpa memanggil LLM.
    assert client.calls.count("agent") == 4
    skipped = [a for a in job.log["agen"] if a["alat"] == [NO_CANDIDATES]]
    assert len(skipped) == 8 and all(a["langkah"] == 0 for a in skipped)


def test_static_filter_rejects_before_poc(tmp_path: Path) -> None:
    # transferFrom pada Token tidak menghitung harga, jadi dugaan AMM dibuang tanpa meminta PoC.
    client = FakeClient(categories=("Price Manipulation by AMM", "Unauthorized Transfer"))
    job = AuditJob(id="a2", project_name="token-uji", audit_dir=tmp_path / "work" / "a2")
    run_audit(job, ARCHIVE, make_deps(tmp_path, client=client))
    assert [p["lolos"] for p in job.log["penyaringan"]] == [False, True]
    assert client.calls.count("poc") == 1
    [finding] = job.snapshot()["report"]["findings"]
    assert finding["category"] == "Unauthorized Transfer"


def test_fix_skipped_when_earlier_fix_already_closes_it(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(StaticFilter, "confirms", lambda *_: True)
    client = FakeClient(categories=("Price Manipulation by AMM", "Unauthorized Transfer"))
    deps = make_deps(tmp_path, client=client)
    job = AuditJob(id="a3", project_name="token-uji", audit_dir=tmp_path / "work" / "a3")
    run_audit(job, ARCHIVE, deps)
    first, second = job.snapshot()["report"]["findings"]
    assert first["fixStatus"] == second["fixStatus"] == "fixed"
    assert "+        require(from == msg.sender" in first["patch"]
    assert "sudah tertutup oleh perbaikan temuan #1" in second["patch"]
    assert client.calls.count("fix") == 1  # temuan kedua tidak meminta perbaikan baru


def test_suspicion_outside_condition_one_is_rejected(tmp_path: Path) -> None:
    # emit_transfer bersifat internal, jadi bukan kandidat Unauthorized Transfer (hanya transferFrom).
    client = FakeClient(suspect=(16, "emit_transfer"))
    deps = make_deps(tmp_path, client=client)
    job = AuditJob(id="a4", project_name="token-uji", audit_dir=tmp_path / "work" / "a4")
    run_audit(job, ARCHIVE, deps)
    assert job.snapshot()["report"]["findings"] == []
    [entry] = [a for a in job.log["agen"] if a["kategori"] == "Unauthorized Transfer"]
    assert entry["dugaan"] == []
    assert entry["ditolak"] == ["src/Token.sol:16 emit_transfer (tidak lolos kondisi 1)"]
    assert "poc" not in client.calls


def test_fix_fails_after_three_attempts(tmp_path: Path) -> None:
    client = FakeClient(fix_edit={"file": "src/Token.sol", "search": "tidak ada", "replace": "x"})
    deps = make_deps(tmp_path, client=client)
    job = AuditJob(id="a2", project_name="token-uji", audit_dir=tmp_path / "work" / "a2")
    run_audit(job, ARCHIVE, deps)
    [finding] = job.snapshot()["report"]["findings"]
    assert finding["fixStatus"] == "fix-failed"
    assert client.calls.count("fix") == 3


def test_compile_failure_stops_at_stage_one(tmp_path: Path) -> None:
    deps = make_deps(tmp_path, forge=FakeForge(fail_build="Error: ParserError"))
    job = AuditJob(id="a3", project_name="token-uji", audit_dir=tmp_path / "work" / "a3")
    run_audit(job, ARCHIVE, deps)
    snapshot = job.snapshot()
    assert snapshot["outcome"] == "compile-failed"
    assert [s["status"] for s in snapshot["stages"]] == ["failed"] + ["waiting"] * 4
    assert "ParserError" in snapshot["compileError"]
    assert snapshot["report"] is None
    assert deps.history.listing()["entries"] == []


def wait_done(client: TestClient, audit_id: str) -> dict:
    for _ in range(200):
        snapshot = client.get(f"/audits/{audit_id}").json()
        if snapshot["outcome"] != "running":
            return snapshot
        time.sleep(0.05)
    raise AssertionError("audit tidak selesai")


def test_api_follows_contract(tmp_path: Path) -> None:
    history = HistoryStore(tmp_path / "riwayat")
    app = create_app(tmp_path / "work", history, lambda: make_deps(tmp_path))
    with TestClient(app) as client:
        response = client.post(
            "/audits",
            data={"projectName": "token-uji"},
            files={"project": ("p.zip", ARCHIVE, "application/zip")},
        )
        assert response.status_code == 201
        audit_id = response.json()["id"]
        assert wait_done(client, audit_id)["outcome"] == "completed"

        report = client.get(f"/audits/{audit_id}/report")
        assert report.headers["content-type"].startswith("text/markdown")
        assert 'filename="laporan-token-uji.md"' in report.headers["content-disposition"]
        fixed = client.get(f"/audits/{audit_id}/fixed-code")
        assert 'filename="kode-diperbaiki-token-uji.zip"' in fixed.headers["content-disposition"]
        assert "src/Token.sol" in zipfile.ZipFile(io.BytesIO(fixed.content)).namelist()

        listing = client.get("/history").json()
        entry_id = listing["entries"][0]["id"]
        one = client.get(f"/history/{entry_id}/archive")
        assert f'filename="{entry_id}.zip"' in one.headers["content-disposition"]
        assert client.get("/history/archive").status_code == 200
        assert client.delete(f"/history/{entry_id}").status_code == 204
        assert client.get("/history").json()["entries"] == []

        assert client.get("/audits/unknown").status_code == 404
        bad = client.post(
            "/audits",
            data={"projectName": "x"},
            files={"project": ("p.zip", b"nope", "application/zip")},
        )
        assert bad.status_code == 400 and "ZIP" in bad.json()["message"]


def test_api_rejects_when_engine_not_ready(tmp_path: Path) -> None:
    app = create_app(
        tmp_path / "work",
        HistoryStore(tmp_path / "r"),
        lambda: make_deps(tmp_path),
        precheck=lambda: "DEEPSEEK_API_KEY belum diatur",
    )
    with TestClient(app) as client:
        response = client.post(
            "/audits",
            data={"projectName": "x"},
            files={"project": ("p.zip", ARCHIVE, "application/zip")},
        )
        assert response.status_code == 503
        assert response.json() == {"message": "DEEPSEEK_API_KEY belum diatur"}
