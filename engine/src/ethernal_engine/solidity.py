"""Pembacaan kode Solidity: daftar berkas proyek dan fungsi beserta lokasinya.

Ekstraksi memakai pemindai sederhana, bukan parser lengkap. Ketepatannya cukup untuk menyaring
fungsi kandidat; keputusan akhir tetap diambil agen dan dibuktikan oleh PoC.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Folder yang bukan kode milik proyek: pustaka, hasil kompilasi, dan pengujian.
EXCLUDED_DIRS = {
    "lib",
    "node_modules",
    "out",
    "cache",
    "artifacts",
    "test",
    "tests",
    "script",
    "scripts",
    ".git",
    "forge-std",
    "typechain",
    "typechain-types",
    "coverage",
}

_CONTRACT_RE = re.compile(r"\b(?:abstract\s+)?(contract|library|interface)\s+(\w+)")
_FUNCTION_RE = re.compile(r"\bfunction\s+(\w+)\s*\(")
_VISIBILITY_RE = re.compile(r"\b(public|external|internal|private)\b")
_HEADER_KEYWORDS = {
    "public",
    "external",
    "internal",
    "private",
    "view",
    "pure",
    "payable",
    "virtual",
    "override",
    "returns",
    "memory",
    "calldata",
    "storage",
}


@dataclass(frozen=True)
class SolFunction:
    file: str  # path relatif terhadap akar proyek, dengan garis miring
    contract: str
    contract_kind: str
    name: str
    params: str
    visibility: str
    modifiers: tuple[str, ...]
    line: int  # baris kata kunci function (mulai 1)
    end_line: int
    body: str

    @property
    def location(self) -> str:
        return f"{self.file}:{self.line}"

    def signature(self) -> str:
        mods = " ".join(self.modifiers)
        return f"{self.contract}.{self.name}({self.params}) {self.visibility} {mods}".strip()


def mask_comments(source: str) -> str:
    """Mengganti isi komentar dengan spasi agar posisi dan nomor baris tetap sama."""
    out: list[str] = []
    i, n = 0, len(source)
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if ch in "\"'":
            end = i + 1
            while end < n and source[end] != ch:
                end += 2 if source[end] == "\\" else 1
            out.append(source[i : end + 1])
            i = end + 1
        elif ch == "/" and nxt == "/":
            end = source.find("\n", i)
            end = n if end == -1 else end
            out.append(" " * (end - i))
            i = end
        elif ch == "/" and nxt == "*":
            end = source.find("*/", i + 2)
            end = n if end == -1 else end + 2
            out.append(re.sub(r"[^\n]", " ", source[i:end]))
            i = end
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _match_bracket(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """Indeks penutup untuk pembuka pada `start`, atau -1."""
    depth = 0
    for index in range(start, len(text)):
        if text[index] == open_ch:
            depth += 1
        elif text[index] == close_ch:
            depth -= 1
            if depth == 0:
                return index
    return -1


def _enclosing_contract(text: str, position: int) -> tuple[str, str]:
    kind, name = "contract", "?"
    for match in _CONTRACT_RE.finditer(text, 0, position):
        kind, name = match.group(1), match.group(2)
    return kind, name


def extract_functions(source: str, file: str) -> list[SolFunction]:
    text = mask_comments(source)
    functions: list[SolFunction] = []
    for match in _FUNCTION_RE.finditer(text):
        params_end = _match_bracket(text, match.end() - 1, "(", ")")
        if params_end == -1:
            continue
        brace = text.find("{", params_end)
        semicolon = text.find(";", params_end)
        if brace == -1 or (semicolon != -1 and semicolon < brace):
            continue  # deklarasi tanpa isi (interface atau abstract)
        body_end = _match_bracket(text, brace, "{", "}")
        if body_end == -1:
            continue
        header = text[params_end + 1 : brace]
        visibility = _VISIBILITY_RE.search(header)
        header_words = re.findall(r"\b([A-Za-z_]\w*)\b", re.sub(r"\([^)]*\)", "", header))
        modifiers = tuple(w for w in header_words if w not in _HEADER_KEYWORDS)
        kind, contract = _enclosing_contract(text, match.start())
        functions.append(
            SolFunction(
                file=file,
                contract=contract,
                contract_kind=kind,
                name=match.group(1),
                params=" ".join(text[match.end() : params_end].split()),
                visibility=visibility.group(1) if visibility else "public",
                modifiers=modifiers,
                line=text.count("\n", 0, match.start()) + 1,
                end_line=text.count("\n", 0, body_end) + 1,
                body=source[brace : body_end + 1],
            )
        )
    return functions


def normalize_path(path: object) -> str:
    """Path berkas dari LLM menjadi bentuk kunci indeks: `./src\\A.sol` -> `src/A.sol`."""
    return str(path).strip().lstrip("./").replace("\\", "/")


def is_project_source(relative: Path) -> bool:
    parts = {part.lower() for part in relative.parts[:-1]}
    name = relative.name.lower()
    # Folder ber-awalan @ adalah paket npm, termasuk yang disalin ke repositori (deps/@openzeppelin).
    vendored = any(part.startswith("@") for part in parts)
    return (
        name.endswith(".sol")
        and not name.endswith(".t.sol")
        and not (parts & EXCLUDED_DIRS)
        and not vendored
    )


def list_sources(root: Path, exclude: set[str] | None = None) -> list[Path]:
    """Berkas .sol milik proyek (tanpa pustaka dan pengujian), path relatif terhadap root."""
    files = [p.relative_to(root) for p in root.rglob("*.sol") if p.is_file()]
    skipped = exclude or set()
    return sorted(p for p in files if is_project_source(p) and p.as_posix() not in skipped)


@dataclass
class ProjectIndex:
    """Kode proyek yang sudah dibaca: isi berkas dan seluruh fungsinya."""

    root: Path
    sources: dict[str, str]
    functions: list[SolFunction]

    @classmethod
    def build(cls, root: Path, exclude: set[str] | None = None) -> ProjectIndex:
        """`exclude`: berkas yang tidak dikompilasi (import-nya tidak ada) dan tidak diperiksa."""
        sources: dict[str, str] = {}
        functions: list[SolFunction] = []
        for relative in list_sources(root, exclude):
            key = relative.as_posix()
            text = (root / relative).read_text(encoding="utf-8", errors="replace")
            sources[key] = text
            functions.extend(extract_functions(text, key))
        return cls(root=root, sources=sources, functions=functions)

    def function_at(self, file: str, line: int) -> SolFunction | None:
        for function in self.functions:
            if function.file == file and function.line <= line <= function.end_line:
                return function
        return None
