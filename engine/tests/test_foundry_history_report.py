import io
import json
import zipfile
from datetime import datetime
from pathlib import Path

import pytest

from ethernal_engine.foundry import PocGroup, PocResult, classify_test_json
from ethernal_engine.history import HistoryNotFound, HistoryStore
from ethernal_engine.report import build_report_markdown
from ethernal_engine.schemas import Finding, FixStatus, Progress
from ethernal_engine.workspace import UploadError, extract_project

from .fakes import project_zip


def suite(*results: dict) -> dict:
    return {
        "test/ethernal/P.t.sol:P": {"test_results": {f"t{i}()": r for i, r in enumerate(results)}}
    }


@pytest.mark.parametrize(
    ("payload", "expected", "group"),
    [
        (suite({"status": "Success", "reason": None}), PocResult.PASSED, PocGroup.PROVEN),
        (
            suite({"status": "Failure", "reason": "ETHERNAL_ASSERT: saldo naik"}),
            PocResult.ASSERTION_FAILED,
            PocGroup.NOT_PROVEN,
        ),
        (
            suite({"status": "Failure", "reason": "assertion failed: 1 != 2"}),
            PocResult.ASSERTION_FAILED,
            PocGroup.NOT_PROVEN,
        ),
        (
            suite({"status": "Failure", "reason": "EvmError: Revert"}),
            PocResult.REVERTED,
            PocGroup.UNVERIFIABLE,
        ),
        ({}, PocResult.ERROR, PocGroup.UNVERIFIABLE),
    ],
)
def test_classify_poc_groups(payload: dict, expected: PocResult, group: PocGroup) -> None:
    run = classify_test_json(payload)
    assert run.result is expected
    assert run.group is group


def test_extract_strips_root_and_rejects_bad_archives(tmp_path: Path) -> None:
    extract_project(project_zip({"src/A.sol": "contract A {}"}), tmp_path / "ok")
    assert (tmp_path / "ok" / "src" / "A.sol").is_file()
    # Arsip yang hanya berisi src/ tidak boleh kehilangan folder src-nya.
    extract_project(project_zip({"src/A.sol": "contract A {}"}, root=""), tmp_path / "bare")
    assert (tmp_path / "bare" / "src" / "A.sol").is_file()
    with pytest.raises(UploadError):
        extract_project(project_zip({"README.md": "x"}), tmp_path / "nosol")
    with pytest.raises(UploadError):
        extract_project(
            project_zip({"src/A.sol": "x", "../evil.sol": "x"}, root=""), tmp_path / "slip"
        )
    with pytest.raises(UploadError):
        extract_project(b"not a zip", tmp_path / "bad")


def finding(status: FixStatus = "fixed") -> Finding:
    return Finding(
        1, "Unauthorized Transfer", "src/Token.sol", 9, "Alasan.", status, "contract P {}", "-a\n+b"
    )


def test_report_markdown_matches_web_format() -> None:
    markdown = build_report_markdown("token-uji", [finding()])
    assert markdown.startswith("# Laporan audit Ethernal: token-uji\n")
    assert "- Kerentanan ditemukan: 1\n- Sudah diperbaiki: 1" in markdown
    assert "- Lokasi: `src/Token.sol:9`" in markdown
    assert "- Status perbaikan: Diperbaiki" in markdown
    empty = build_report_markdown("x", [])
    assert "Tidak ada kerentanan yang terbukti" in empty


def test_progress_snapshot_shape() -> None:
    progress = Progress()
    progress.statuses.update({1: "done", 2: "running"})
    progress.running_fraction = 0.5
    progress.category_current = 6
    snapshot = progress.to_json(10)
    assert snapshot["progressPercent"] == 40
    assert snapshot["categoryProgress"] == {"current": 6, "total": 10}
    assert snapshot["report"] is None


def test_history_save_list_archive_delete(tmp_path: Path) -> None:
    store = HistoryStore(tmp_path / "riwayat")
    fixed = tmp_path / "fixed"
    (fixed / "src").mkdir(parents=True)
    (fixed / "src" / "Token.sol").write_text("contract T {}", encoding="utf-8")
    when = datetime(2026, 12, 2, 14, 32).astimezone()
    first = store.save("Token ERC20 Uji", when, "# laporan", fixed, 2, 1, {"a": 1})
    second = store.save("Token ERC20 Uji", when, "# laporan", fixed, 0, 0, {})
    assert first == "2026-12-02_1432_token-erc20-uji"
    assert second == "2026-12-02_1432_token-erc20-uji-2"

    listing = store.listing()
    assert listing["directory"].endswith(("riwayat\\", "riwayat/"))
    entry = next(e for e in listing["entries"] if e["id"] == first)
    assert entry == {
        "id": first,
        "projectName": "Token ERC20 Uji",
        "folder": f"riwayat/{first}",
        "auditedAt": when.isoformat(timespec="seconds"),
        "foundCount": 2,
        "fixedCount": 1,
    }
    names = zipfile.ZipFile(io.BytesIO(store.archive(first))).namelist()
    assert set(names) == {
        "laporan-token-erc20-uji.md",
        "kode-diperbaiki/src/Token.sol",
        "ringkasan.json",
    }
    summary = json.loads(zipfile.ZipFile(io.BytesIO(store.archive(first))).read("ringkasan.json"))
    assert summary["foundCount"] == 2
    all_names = zipfile.ZipFile(io.BytesIO(store.archive_all())).namelist()
    assert f"riwayat/{second}/ringkasan.json" in all_names

    store.delete(first)
    assert [e["id"] for e in store.listing()["entries"]] == [second]
    with pytest.raises(HistoryNotFound):
        store.delete("../../etc")


def test_npm_lockfile_created_by_engine_is_not_exported(tmp_path: Path, monkeypatch) -> None:
    from ethernal_engine import workspace

    def fake_run(command: list[str], cwd: Path, timeout_s: int) -> tuple[bool, str]:
        (cwd / "package-lock.json").write_text("{}", encoding="utf-8")
        (cwd / "node_modules" / "@openzeppelin").mkdir(parents=True)
        return True, "added 1 package"

    monkeypatch.setattr(workspace, "_run", fake_run)
    root = tmp_path / "ws"
    (root / "contracts").mkdir(parents=True)
    (root / "contracts" / "A.sol").write_text("contract A {}", encoding="utf-8")
    (root / "package.json").write_text("{}", encoding="utf-8")
    std = tmp_path / "std" / "src"
    std.mkdir(parents=True)
    (std / "Test.sol").write_text("// stub", encoding="utf-8")
    ws = workspace.Workspace(original=root, root=root)
    workspace.install_libraries(ws, std.parent, 10)
    out = tmp_path / "out"
    workspace.export_copy(ws, out)
    assert sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()) == [
        "contracts/A.sol",
        "package.json",
    ]
