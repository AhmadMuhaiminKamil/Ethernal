"""PoC yang belum berjalan ditulis ulang paling banyak tiga kali; hasil yang sudah berjalan final."""

from pathlib import Path

from ethernal_engine import prompts
from ethernal_engine.agent import Suspicion
from ethernal_engine.categories import CATEGORIES
from ethernal_engine.foundry import (
    PocGroup,
    PocResult,
    PocRun,
    compile_errors,
    failure_trace,
)
from ethernal_engine.verification import prove
from ethernal_engine.workspace import Workspace

from .fakes import POC_CODE, VULNERABLE_TOKEN, FakeForge

BLOCK = f"```solidity\n{POC_CODE}\n```"
BROKEN = PocRun(PocResult.COMPILE_ERROR, "Error (7576): Undeclared identifier")
PASSED = PocRun(PocResult.PASSED, "1 pengujian lolos.")


class ScriptedForge(FakeForge):
    def __init__(self, runs: list[PocRun]) -> None:
        super().__init__()
        self.runs = runs

    def run_poc(self, project: Path, name: str, code: str) -> PocRun:
        return self.runs.pop(0)


class Writer:
    def __init__(self, answers: list[str]) -> None:
        self.answers = answers
        self.tasks: list[str] = []

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        assert messages[0]["content"] == prompts.POC_SYSTEM
        self.tasks.append(messages[1]["content"])
        return {"role": "assistant", "content": self.answers.pop(0)}


def run(tmp_path: Path, runs: list[PocRun], answers: list[str]):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "Token.sol").write_text(VULNERABLE_TOKEN, encoding="utf-8")
    suspicion = Suspicion(CATEGORIES[9], "src/Token.sol", 9, "transferFrom", "Tanpa allowance.")
    writer = Writer(answers)
    ws = Workspace(original=tmp_path, root=tmp_path)
    return prove(suspicion, 1, ws, ScriptedForge(runs), writer), writer


def test_compile_error_is_sent_back_and_rewritten(tmp_path: Path) -> None:
    proof, writer = run(tmp_path, [BROKEN, PASSED], [BLOCK] * 2)
    assert proof.proven and proof.attempts == 2
    assert "Undeclared identifier" not in writer.tasks[0]
    assert "Undeclared identifier" in writer.tasks[1] and POC_CODE in writer.tasks[1]


def test_failed_assertion_is_final(tmp_path: Path) -> None:
    runs = [PocRun(PocResult.ASSERTION_FAILED, "gagal"), PASSED]
    proof, writer = run(tmp_path, runs, [BLOCK] * 2)
    assert not proof.proven and proof.attempts == 1 and len(writer.tasks) == 1


def test_reverted_poc_is_rewritten_with_its_trace(tmp_path: Path) -> None:
    reverted = PocRun(PocResult.REVERTED, "setUp(): only core", trace="Vault::init() [Revert]")
    proof, writer = run(tmp_path, [reverted, PASSED], [BLOCK] * 2)
    assert proof.proven and proof.attempts == 2
    assert "only core" in writer.tasks[1] and "Vault::init() [Revert]" in writer.tasks[1]


def test_gives_up_after_three_attempts(tmp_path: Path) -> None:
    proof, writer = run(tmp_path, [BROKEN] * 4, [BLOCK] * 4)
    assert proof.run.group is PocGroup.UNVERIFIABLE
    assert proof.attempts == len(writer.tasks) == 3


def test_answer_without_code_is_retried(tmp_path: Path) -> None:
    proof, _ = run(tmp_path, [PASSED], ["maaf", BLOCK])
    assert proof.proven and proof.attempts == 2


MOCKS_ONLY = BLOCK.replace('import {Token} from "../../src/Token.sol";\n', "contract Token {}\n")


def test_poc_with_only_mocks_is_rewritten_without_running(tmp_path: Path) -> None:
    assert MOCKS_ONLY != BLOCK
    proof, writer = run(tmp_path, [PASSED], [MOCKS_ONLY, BLOCK])
    assert proof.proven and proof.attempts == 2
    assert prompts.POC_ONLY_MOCKS in writer.tasks[1]


def test_poc_with_only_mocks_never_proves_anything(tmp_path: Path) -> None:
    proof, _ = run(tmp_path, [], [MOCKS_ONLY] * 3)
    assert not proof.proven and proof.group is PocGroup.UNVERIFIABLE and proof.attempts == 3


def test_error_brings_only_the_matching_hint() -> None:
    text = prompts.poc_reverted("setUp(): Contracts not allowed", "")
    assert "vm.startPrank(attacker, attacker)" in text and "_clone" not in text
    assert "Petunjuk perbaikan" not in prompts.poc_compile_failed("Undeclared identifier")


def test_compile_errors_drop_warnings_and_forge_std() -> None:
    text = (
        "Error: Found incompatible versions:\n    lib/forge-std/src/Test.sol >=0.6.2\n"
        "    node_modules/ERC20.sol ^0.8.0\n\nWarning (2018): mutability\n  --> a.sol"
    )
    found = compile_errors(text)
    assert "ERC20.sol ^0.8.0" in found and "forge-std" not in found and "mutability" not in found


def test_trace_stops_at_the_failure() -> None:
    trace = failure_trace(
        "Traces:\n  setUp() " + "ab" * 60 + "\n  [Revert] only core\nSuite result: FAILED"
    )
    assert trace.endswith("only core") and "<data>" in trace
