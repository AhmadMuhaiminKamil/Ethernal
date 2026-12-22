"""LLM dan Foundry palsu agar alur audit dapat diuji tanpa jaringan."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

from ethernal_engine import prompts
from ethernal_engine.foundry import BuildOutcome, Forge, PocResult, PocRun
from ethernal_engine.workspace import FORGE_STD_VERSION

VULNERABLE_TOKEN = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Token {
    mapping(address => uint256) public balanceOf;

    constructor() { balanceOf[msg.sender] = 1000; }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit_transfer(from, to);
        return true;
    }

    function emit_transfer(address, address) internal {}
}
"""

VULNERABLE_LINE = "        balanceOf[from] -= amount;\n"
FIXED_SNIPPET = '        require(from == msg.sender, "not owner");\n' + VULNERABLE_LINE

POC_CODE = """pragma solidity ^0.8.20;
import {Test} from "forge-std/Test.sol";
import {Token} from "../../src/Token.sol";
contract EthernalPoC1 is Test { function testExploit() public {} }"""


def project_zip(files: dict[str, str], root: str = "token-uji") -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        for name, text in files.items():
            bundle.writestr(f"{root}/{name}" if root else name, text)
    return buffer.getvalue()


def _tool_call(name: str, arguments: dict, call_id: str = "call-1") -> dict:
    return {
        "role": "assistant",
        "content": "",
        "reasoning_content": "berpikir",
        "tool_calls": [
            {
                "id": call_id,
                "type": "function",
                "function": {"name": name, "arguments": json.dumps(arguments)},
            }
        ],
    }


class FakeClient:
    """Agen hanya menduga kategori Unauthorized Transfer pada Token.transferFrom."""

    def __init__(
        self,
        fix_edit: dict | None = None,
        categories: tuple[str, ...] = ("Unauthorized Transfer",),
        suspect: tuple[int, str] = (9, "transferFrom"),
    ) -> None:
        self.calls: list[str] = []
        self.categories = categories
        self.suspect = suspect  # (baris, nama fungsi) yang diajukan agen sebagai dugaan
        self.fix_edit = fix_edit or {
            "file": "src/Token.sol",
            "search": VULNERABLE_LINE,
            "replace": FIXED_SNIPPET,
        }

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        system = messages[0]["content"]
        if system == prompts.AGENT_SYSTEM:
            self.calls.append("agent")
            task = messages[1]["content"]
            if not any(m.get("role") == "tool" for m in messages):
                return _tool_call("find_candidate_functions", {})
            suspicions = []
            if any(name in task for name in self.categories):
                suspicions = [
                    {
                        "file": "src/Token.sol",
                        "line": self.suspect[0],
                        "function": self.suspect[1],
                        "reason": "Tanpa pemeriksaan allowance.",
                    }
                ]
            return _tool_call("submit_conclusion", {"suspicions": suspicions}, "call-2")
        if system == prompts.POC_SYSTEM:
            self.calls.append("poc")
            return {"role": "assistant", "content": f"```solidity\n{POC_CODE}\n```"}
        if system == prompts.FIX_SYSTEM:
            self.calls.append("fix")
            return {
                "role": "assistant",
                "content": "```json\n" + json.dumps({"edits": [self.fix_edit]}) + "\n```",
            }
        self.calls.append("explain")
        return {
            "role": "assistant",
            "content": "Fungsi `transferFrom` memindahkan token siapa saja.",
        }


class FakeForge(Forge):
    """Kompilasi selalu berhasil kecuali `fail_build`; PoC berhasil selama celah masih ada."""

    def __init__(self, fail_build: str | None = None) -> None:
        super().__init__("forge", 60)
        self.fail_build = fail_build

    def build(self, project: Path) -> BuildOutcome:
        if self.fail_build:
            return BuildOutcome(False, self.fail_build)
        return BuildOutcome(True, "Compiler run successful")

    def run_poc(self, project: Path, name: str, code: str) -> PocRun:
        source = (project / "src" / "Token.sol").read_text(encoding="utf-8")
        if "require(from == msg.sender" in source:
            return PocRun(PocResult.REVERTED, "testExploit(): not owner")
        return PocRun(PocResult.PASSED, "1 pengujian lolos.")


def fake_forge_std(cache_dir: Path) -> None:
    target = cache_dir / f"forge-std-{FORGE_STD_VERSION}" / "src"
    target.mkdir(parents=True, exist_ok=True)
    (target / "Test.sol").write_text("// stub\n", encoding="utf-8")
