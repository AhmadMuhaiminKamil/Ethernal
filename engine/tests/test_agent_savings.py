"""Penghematan token yang tidak boleh mengubah hasil, serta bug proyek Foundry."""

import io
import zipfile
from pathlib import Path

from ethernal_engine import prompts
from ethernal_engine.agent import NO_CANDIDATES, AgentTools, investigate
from ethernal_engine.categories import CATEGORIES
from ethernal_engine.cli import zip_folder
from ethernal_engine.solidity import ProjectIndex
from ethernal_engine.workspace import Workspace, write_foundry_config

from .fakes import VULNERABLE_TOKEN, FakeClient


def token_index(tmp_path: Path) -> ProjectIndex:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "Token.sol").write_text(VULNERABLE_TOKEN, encoding="utf-8")
    return ProjectIndex.build(tmp_path)


def category(name: str):
    return next(c for c in CATEGORIES if c.name == name)


def test_category_without_candidates_skips_llm(tmp_path: Path) -> None:
    client = FakeClient()
    result = investigate(category("Approval Not Cleared"), token_index(tmp_path), client, 24)
    assert client.calls == []  # LLM tidak dipanggil sama sekali
    assert (result.suspicions, result.steps, result.concluded) == ([], 0, True)
    assert result.trace == [NO_CANDIDATES]


def test_category_with_candidates_still_uses_llm(tmp_path: Path) -> None:
    client = FakeClient()
    result = investigate(category("Unauthorized Transfer"), token_index(tmp_path), client, 24)
    assert client.calls == ["agent", "agent"]
    assert [s.function for s in result.suspicions] == ["transferFrom"]


def test_identical_tool_call_is_not_sent_twice(tmp_path: Path) -> None:
    tools = AgentTools(token_index(tmp_path), category("Unauthorized Transfer"))
    first = tools.execute("read_code", {"file": "src/Token.sol"})
    assert "transferFrom" in first
    assert "sama persis" in tools.execute("read_code", {"file": "src/Token.sol"})
    # Argumen berbeda tetap dijalankan dan dikirim isinya.
    assert "transferFrom" in tools.execute("read_code", {"file": "src/Token.sol", "start_line": 9})
    assert "transferFrom" in tools.execute("search_code", {"pattern": "transferFrom"})


def test_foundry_project_with_own_remappings_keeps_every_file(tmp_path: Path) -> None:
    # Import lewat remapping proyek sendiri (@oz/ -> lib/...) tidak dikenali modul imports,
    # tetapi berkasnya tetap harus diperiksa agen karena Foundry dapat mengompilasinya.
    (tmp_path / "src").mkdir()
    (tmp_path / "foundry.toml").write_text("[profile.default]\n", encoding="utf-8")
    (tmp_path / "remappings.txt").write_text("@oz/=lib/openzeppelin/contracts/\n", encoding="utf-8")
    (tmp_path / "src" / "Vault.sol").write_text(
        'import "@oz/token/ERC20.sol";\ncontract Vault { function deposit() external {} }\n',
        encoding="utf-8",
    )
    ws = Workspace(original=tmp_path, root=tmp_path)
    write_foundry_config(ws)
    assert ws.skipped == set()
    assert list(ProjectIndex.build(tmp_path, ws.skipped).sources) == ["src/Vault.sol"]


def test_cli_zip_matches_website_upload(tmp_path: Path) -> None:
    project = tmp_path / "token-uji"
    for name in ("src/Token.sol", "node_modules/x/Lib.sol", "out/Token.json"):
        (project / name).parent.mkdir(parents=True, exist_ok=True)
        (project / name).write_text("x", encoding="utf-8")
    names = zipfile.ZipFile(io.BytesIO(zip_folder(project))).namelist()
    assert names == ["token-uji/src/Token.sol"]


def test_poc_import_check_follows_forge_std_range() -> None:
    from ethernal_engine.verification import poc_can_import

    assert poc_can_import("pragma solidity ^0.8.0;")
    assert poc_can_import("pragma solidity >=0.6.0 <0.8.0;")
    assert poc_can_import("pragma solidity 0.6 .12;")
    assert poc_can_import("// tanpa pragma")
    assert not poc_can_import("pragma solidity ^0.5.16;")
    assert not poc_can_import("pragma solidity 0.4.24;")
    assert not poc_can_import("pragma solidity >=0.6.0 <0.6.2;")


def test_last_step_asks_for_conclusion(tmp_path: Path) -> None:
    seen: list[str] = []

    class Wanderer(FakeClient):
        def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
            seen.append(messages[-1]["content"])
            return {"role": "assistant", "content": "masih berpikir"}

    investigate(category("Unauthorized Transfer"), token_index(tmp_path), Wanderer(), 3)
    assert [text == prompts.AGENT_LAST_STEP for text in seen] == [False, False, True]
