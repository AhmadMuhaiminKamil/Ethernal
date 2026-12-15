"""Tahap 3 dan 4: pembuktian dugaan dengan PoC, lalu perbaikan kode dan uji ulang."""

from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import prompts
from .agent import Suspicion
from .config import MAX_FIX_ATTEMPTS
from .foundry import Forge, PocGroup, PocResult, PocRun
from .llm import ChatClient, code_block
from .solidity import ProjectIndex, normalize_path
from .workspace import Workspace, pinned_solc

MAX_CONTEXT_CHARS = 120_000
_PRAGMA_RE = re.compile(r"pragma\s+solidity\s+([^;]+);")
_COMPARATOR_RE = re.compile(r"(\^|~|>=|<=|>|<|=)?\s*(\d+)\.(\d+)(?:\s*\.\s*(\d+))?")
# Versi yang diterima forge-std v1.13.0 (>=0.6.2 <0.9.0), yang di-import setiap PoC.
_POC_VERSIONS = (
    [(0, 6, p) for p in range(2, 13)]
    + [(0, 7, p) for p in range(7)]
    + [(0, 8, p) for p in range(31)]
)


def _allows(pragma: str, version: tuple[int, int, int]) -> bool:
    """Apakah ekspresi pragma (mis. "^0.5.16", ">=0.6.0 <0.8.0") menerima `version`."""
    for alternative in pragma.split("||"):
        ok = True
        for op, major, minor, patch in _COMPARATOR_RE.findall(alternative):
            bound = (int(major), int(minor), int(patch or 0))
            if op == "^":
                upper = (0, bound[1] + 1, 0) if bound[0] == 0 else (bound[0] + 1, 0, 0)
                ok = bound <= version < upper
            elif op == "~":
                ok = bound <= version < (bound[0], bound[1] + 1, 0)
            else:
                ok = {
                    ">=": version >= bound,
                    "<=": version <= bound,
                    ">": version > bound,
                    "<": version < bound,
                }.get(op, version == bound)
            if not ok:
                break
        if ok:
            return True
    return False


def poc_can_import(source: str) -> bool:
    """False bila pragma berkas tidak bisa dikompilasi bersama forge-std (mis. ^0.5.16)."""
    pragmas = _PRAGMA_RE.findall(source)
    return any(all(_allows(p, v) for p in pragmas) for v in _POC_VERSIONS)


# PoC yang gagal (assertion tidak terpenuhi atau transaksi dibatalkan) berarti celah tertutup.
_POC_BLOCKED = {PocResult.ASSERTION_FAILED, PocResult.REVERTED}


def describe(suspicion: Suspicion) -> str:
    return (
        f"Kategori: {suspicion.category.name}\n"
        f"Lokasi: {suspicion.file}:{suspicion.line} (fungsi {suspicion.function})\n"
        f"Alasan: {suspicion.reason}\n"
        f"Dasar dugaan: {suspicion.evidence or '-'}"
    )


def related_files(index: ProjectIndex, start: str, graph: dict[str, list[str]]) -> list[str]:
    """Berkas dugaan beserta berkas proyek yang diimpornya (rekursif).

    `graph` adalah hasil penyelesaian import (`ImportPlan.graph`), termasuk import yang tidak
    relatif seperti `interfaces/IFoo.sol`.
    """
    ordered: list[str] = []
    pending = [start]
    while pending:
        current = pending.pop(0)
        if current in ordered or current not in index.sources:
            continue
        ordered.append(current)
        pending.extend(graph.get(current, []))
    return ordered


def source_context(index: ProjectIndex, start: str, graph: dict[str, list[str]]) -> str:
    chunks: list[str] = []
    size = 0
    for file in related_files(index, start, graph):
        chunk = f"// ==== {file} ====\n{index.sources[file]}\n"
        if size + len(chunk) > MAX_CONTEXT_CHARS and chunks:
            chunks.append(f"// ==== {file} (dipotong karena terlalu panjang) ====\n")
            continue
        chunks.append(chunk)
        size += len(chunk)
    return "\n".join(chunks)


def project_info(ws: Workspace, suspicion: Suspicion, index: ProjectIndex) -> str:
    pragma = _PRAGMA_RE.search(index.sources.get(suspicion.file, ""))
    remappings = ws.root / "remappings.txt"
    lines = [
        f"Path berkas dugaan dari test/ethernal: ../../{suspicion.file}",
        f"Versi Solidity pada berkas dugaan: {pragma.group(1).strip() if pragma else 'tidak disebut'}",
        'forge-std tersedia: import {Test} from "forge-std/Test.sol";',
    ]
    if solc := pinned_solc(ws.root):
        lines.append(
            f"Kompiler proyek dikunci ke solc {solc}: PoC WAJIB memakai pragma yang menerima "
            f"versi itu, mis. `pragma solidity {solc};`."
        )
    if not poc_can_import(index.sources.get(suspicion.file, "")):
        lines.append(
            "PENTING: versi Solidity berkas dugaan tidak dapat dikompilasi bersama forge-std "
            "(>=0.6.2 <0.9.0). Jangan meng-import berkas itu. Tulis PoC dengan pragma ^0.8.0, "
            'deploy kontraknya memakai vm.deployCode("<path berkas dari root>:<NamaKontrak>", '
            "abi.encode(<argumen constructor>)), lalu panggil lewat interface yang ditulis di PoC."
        )
    if remappings.is_file():
        lines.append("remappings.txt:\n" + remappings.read_text(encoding="utf-8", errors="replace"))
    elif ws.imports.remappings:
        lines.append(
            "Remapping import yang berlaku (sudah diatur di foundry.toml):\n"
            + "\n".join(ws.imports.remappings)
        )
    if (ws.root / "node_modules" / "@openzeppelin").is_dir():
        lines.append("Pustaka @openzeppelin tersedia lewat node_modules.")
    return "\n".join(lines)


def ask(client: ChatClient, system: str, user: str) -> str:
    reply = client.chat([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return str(reply.get("content") or "")


@dataclass
class ProofResult:
    suspicion: Suspicion
    poc_code: str | None
    run: PocRun

    @property
    def proven(self) -> bool:
        return self.poc_code is not None and self.run.group is PocGroup.PROVEN


def prove(
    suspicion: Suspicion, number: int, ws: Workspace, forge: Forge, client: ChatClient
) -> ProofResult:
    index = ProjectIndex.build(ws.root, ws.skipped)
    name = f"EthernalPoC{number}"
    user = prompts.poc_task(
        suspicion.category,
        describe(suspicion),
        name,
        source_context(index, suspicion.file, ws.imports.graph),
        project_info(ws, suspicion, index),
    )
    code = code_block(ask(client, prompts.POC_SYSTEM, user), "solidity")
    if not code:
        return ProofResult(
            suspicion, None, PocRun(PocResult.ERROR, "LLM tidak menghasilkan kode PoC.")
        )
    return ProofResult(suspicion, code, forge.run_poc(ws.root, name, code))


@dataclass
class FixResult:
    fixed: bool
    attempts: int
    patch: str
    log: list[str] = field(default_factory=list)


def parse_edits(text: str) -> list[dict]:
    raw = code_block(text, "json") or text
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    edits = data.get("edits") if isinstance(data, dict) else None
    return [
        e for e in edits or [] if isinstance(e, dict) and {"file", "search", "replace"} <= e.keys()
    ]


def apply_edits(
    root: Path, edits: list[dict], allowed: set[str]
) -> tuple[dict[str, str], str | None]:
    """Menerapkan edit pada berkas proyek. Mengembalikan isi asli berkas yang diubah, atau galat."""
    originals: dict[str, str] = {}
    staged: dict[str, str] = {}
    for edit in edits:
        file = normalize_path(edit["file"])
        if file not in allowed:
            return {}, f"Berkas {file} bukan berkas kode proyek yang boleh diubah."
        current = staged.get(file) or (root / file).read_text(encoding="utf-8")
        originals.setdefault(file, current)
        search = str(edit["search"])
        if not search or current.count(search) != 1:
            return {}, f"Potongan `search` pada {file} tidak ditemukan tepat satu kali."
        staged[file] = current.replace(search, str(edit["replace"]), 1)
    for file, text in staged.items():
        (root / file).write_text(text, encoding="utf-8")
    return originals, None


def restore(root: Path, originals: dict[str, str]) -> None:
    for file, text in originals.items():
        (root / file).write_text(text, encoding="utf-8")


def unified_diff(root: Path, originals: dict[str, str]) -> str:
    parts: list[str] = []
    for file, before in originals.items():
        after = (root / file).read_text(encoding="utf-8")
        parts.extend(
            difflib.unified_diff(
                before.splitlines(keepends=True),
                after.splitlines(keepends=True),
                fromfile=f"a/{file}",
                tofile=f"b/{file}",
            )
        )
    return "".join(parts).rstrip("\n")


def fix(
    proof: ProofResult,
    number: int,
    ws: Workspace,
    forge: Forge,
    client: ChatClient,
    earlier_fixes: list[int] | None = None,
) -> FixResult:
    """Paling banyak tiga percobaan; berhasil bila kode tetap dapat dikompilasi dan PoC gagal."""
    assert proof.poc_code is not None
    poc_name = f"EthernalPoC{number}"
    if earlier_fixes:
        # Perbaikan temuan sebelumnya bisa saja sudah menutup celah ini (mis. fungsi yang sama).
        current = forge.run_poc(ws.root, poc_name, proof.poc_code)
        if current.result in _POC_BLOCKED:
            refs = ", ".join(f"#{n}" for n in earlier_fixes)
            return FixResult(
                True,
                0,
                f"# Tidak ada perubahan tambahan: celah ini sudah tertutup oleh perbaikan temuan {refs}.",
                [f"PoC sudah gagal ({current.result}) setelah perbaikan temuan {refs}"],
            )
    feedback: str | None = None
    last_patch = ""
    log: list[str] = []
    for attempt in range(1, MAX_FIX_ATTEMPTS + 1):
        index = ProjectIndex.build(ws.root, ws.skipped)
        user = prompts.fix_task(
            describe(proof.suspicion),
            proof.poc_code,
            proof.run.detail,
            source_context(index, proof.suspicion.file, ws.imports.graph),
            feedback,
        )
        edits = parse_edits(ask(client, prompts.FIX_SYSTEM, user))
        originals, error = (
            apply_edits(ws.root, edits, set(index.sources))
            if edits
            else ({}, "Tidak ada edit yang valid.")
        )
        if error:
            feedback = error
            log.append(f"percobaan {attempt}: {error}")
            continue
        last_patch = unified_diff(ws.root, originals)
        build = forge.build(ws.root)
        if not build.ok:
            restore(ws.root, originals)
            feedback = f"Kode hasil perbaikan gagal dikompilasi:\n{build.message}"
            log.append(f"percobaan {attempt}: gagal kompilasi")
            continue
        rerun = forge.run_poc(ws.root, poc_name, proof.poc_code)
        if rerun.result in _POC_BLOCKED:
            log.append(f"percobaan {attempt}: berhasil, PoC gagal ({rerun.result})")
            return FixResult(True, attempt, last_patch, log)
        restore(ws.root, originals)
        feedback = (
            "PoC masih berhasil pada kode yang diperbaiki."
            if rerun.result is PocResult.PASSED
            else f"PoC tidak dapat dikompilasi atau dijalankan pada kode yang diperbaiki:\n{rerun.detail}"
        )
        log.append(f"percobaan {attempt}: belum berhasil ({rerun.result})")
    return FixResult(False, MAX_FIX_ATTEMPTS, last_patch, log)
