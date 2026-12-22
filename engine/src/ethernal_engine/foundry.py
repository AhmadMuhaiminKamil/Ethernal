"""Menjalankan Foundry: kompilasi proyek dan eksekusi PoC pada simulasi EVM lokal."""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path

POC_DIR = "test/ethernal"
# Pesan pada setiap assertion PoC. Kegagalan dengan penanda ini berarti serangan dijalankan
# sampai assertion tetapi kondisi kontrak tidak berubah (kelompok "tidak terbukti", 3.2.4).
ASSERT_MARKER = "ETHERNAL_ASSERT"
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class PocResult(StrEnum):
    PASSED = "passed"  # seluruh assertion lolos
    ASSERTION_FAILED = "assertion-failed"
    REVERTED = "reverted"  # berhenti karena kesalahan selain assertion
    COMPILE_ERROR = "compile-error"
    ERROR = "error"  # Foundry tidak menghasilkan hasil pengujian


class PocGroup(StrEnum):
    """Kelompok hasil eksekusi PoC (subbab 3.2.4)."""

    PROVEN = "terbukti"
    NOT_PROVEN = "tidak-terbukti"
    UNVERIFIABLE = "tidak-dapat-diverifikasi"


def group_of(result: PocResult) -> PocGroup:
    if result is PocResult.PASSED:
        return PocGroup.PROVEN
    if result is PocResult.ASSERTION_FAILED:
        return PocGroup.NOT_PROVEN
    return PocGroup.UNVERIFIABLE


@dataclass(frozen=True)
class CommandOutput:
    returncode: int
    stdout: str
    stderr: str

    @property
    def text(self) -> str:
        return _ANSI_RE.sub("", f"{self.stdout}\n{self.stderr}").strip()


@dataclass(frozen=True)
class BuildOutcome:
    ok: bool
    message: str


@dataclass(frozen=True)
class PocRun:
    result: PocResult
    detail: str
    trace: str = ""  # jejak eksekusi, hanya untuk PoC yang berhenti sebelum assertion

    @property
    def group(self) -> PocGroup:
        return group_of(self.result)


def tail(text: str, limit: int = 4000) -> str:
    return text if len(text) <= limit else "...\n" + text[-limit:]


def failure_trace(text: str, limit: int = 3000) -> str:
    """Bagian akhir jejak eksekusi sampai kegagalan, tanpa ringkasan Foundry di bawahnya."""
    start = text.find("Traces:")
    if start == -1:
        return ""
    ends = [text.find(mark, start) for mark in ("Backtrace:", "Suite result:")]
    end = min((e for e in ends if e != -1), default=None)
    # Data heksadesimal panjang (bytecode, calldata) mendesak keluar baris yang menjelaskan kegagalan.
    trace = re.sub(r"(?:0x)?[0-9a-fA-F]{80,}", "<data>", text[start:end])
    return tail(trace.strip(), limit)


def compile_errors(text: str, limit: int = 4000) -> str:
    """Galat kompilasi saja, tanpa peringatan dan tanpa daftar versi forge-std yang panjang."""
    blocks = [b for b in re.split(r"\n\s*\n", text) if re.search(r"^Error|Error:", b, re.M)]
    blocks = [b for b in blocks if not b.lstrip().startswith(("Warning", "warning"))]
    lines = [
        x for x in "\n\n".join(blocks).splitlines() if not x.strip().startswith("lib/forge-std")
    ]
    found = "\n".join(lines).strip()
    return found[:limit] if found else tail(text, limit)


def _foundry_env() -> dict[str, str]:
    env = dict(os.environ)
    # Hanya PoC Ethernal yang dikompilasi sebagai pengujian; pengujian dan skrip bawaan proyek
    # tidak ikut agar kesalahannya tidak menggagalkan audit.
    env["FOUNDRY_TEST"] = POC_DIR
    env["FOUNDRY_SCRIPT"] = ".ethernal-no-script"
    # Lint bawaan `forge build` hanya menambah peringatan gaya pada log, bukan galat kompilasi.
    env["FOUNDRY_LINT_LINT_ON_BUILD"] = "false"
    # Bila aktif, Foundry mengganti `new Kontrak()` dengan pencarian artefak sehingga PoC yang benar
    # dapat gagal karena nama artefak ganda, library yang belum tertaut, atau DeployHelper rusak.
    env["FOUNDRY_DYNAMIC_TEST_LINKING"] = "false"
    env.setdefault("NO_COLOR", "1")
    return env


def classify_test_json(payload: dict) -> PocRun:
    results = [
        (name, result)
        for suite in payload.values()
        if isinstance(suite, dict)
        for name, result in (suite.get("test_results") or {}).items()
    ]
    if not results:
        return PocRun(PocResult.ERROR, "Foundry tidak menemukan fungsi pengujian pada PoC.")
    failures = [(n, r) for n, r in results if str(r.get("status")).lower() != "success"]
    if not failures:
        return PocRun(PocResult.PASSED, f"{len(results)} pengujian lolos.")
    reasons = "\n".join(f"{name}: {result.get('reason')}" for name, result in failures)
    assertion = all(
        ASSERT_MARKER in str(r.get("reason")) or "assertion failed" in str(r.get("reason")).lower()
        for _, r in failures
    )
    return PocRun(PocResult.ASSERTION_FAILED if assertion else PocResult.REVERTED, reasons)


def _extract_json(stdout: str) -> dict | None:
    start = stdout.find("{")
    if start == -1:
        return None
    try:
        value = json.loads(stdout[start:])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


class Forge:
    def __init__(self, forge_bin: str, timeout_s: int) -> None:
        self.forge_bin = forge_bin
        self.timeout_s = timeout_s

    def run(self, args: list[str], cwd: Path) -> CommandOutput:
        try:
            completed = subprocess.run(
                [self.forge_bin, *args],
                cwd=cwd,
                env=_foundry_env(),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout_s,
            )
        except FileNotFoundError:
            return CommandOutput(127, "", f"Foundry tidak ditemukan ({self.forge_bin}).")
        except subprocess.TimeoutExpired:
            return CommandOutput(124, "", f"Perintah forge melewati batas {self.timeout_s} detik.")
        return CommandOutput(completed.returncode, completed.stdout, completed.stderr)

    def build(self, project: Path) -> BuildOutcome:
        output = self.run(["build"], project)
        return BuildOutcome(output.returncode == 0, tail(output.text))

    def run_poc(self, project: Path, name: str, code: str) -> PocRun:
        """Menulis PoC ke test/ethernal, menjalankannya sekali, lalu menghapusnya lagi."""
        path = project / POC_DIR / f"{name}.t.sol"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, encoding="utf-8")
        try:
            match = ["test", "--match-path", f"{POC_DIR}/{name}.t.sol"]
            output = self.run([*match, "--json"], project)
            payload = _extract_json(output.stdout)
            if payload is not None:
                run = classify_test_json(payload)
                if run.result is PocResult.REVERTED:
                    # Pesan seperti "EvmError: Revert" tidak menunjukkan panggilan yang gagal.
                    trace = self.run([*match, "-vvvv"], project).text
                    run = replace(run, trace=failure_trace(trace))
                return run
        finally:
            path.unlink(missing_ok=True)
        text = output.text
        if "compil" in text.lower() or "error" in text.lower():
            return PocRun(PocResult.COMPILE_ERROR, compile_errors(text))
        return PocRun(PocResult.ERROR, tail(text))
