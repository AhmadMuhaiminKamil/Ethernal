"""Penyelesaian import Solidity untuk proyek non-Foundry (Brownie, Hardhat, Truffle, arsip lepas).

Banyak proyek memakai import yang tidak relatif, misalnya `interfaces/IFoo.sol` (dihitung dari root
proyek Brownie), `deps/@openzeppelin/...` (pustaka yang disalin ke repositori), atau
`@openzeppelin/...` yang diarahkan lewat konfigurasi alat lain. Foundry tidak mengenal konfigurasi
itu, jadi modul ini mencari berkas tujuan setiap import di dalam proyek lalu menyusun remapping.

Berkas yang import-nya tidak ditemukan sama sekali (sumbernya memang tidak ikut diunggah) beserta
berkas yang bergantung padanya dilewati dari kompilasi agar sisa proyek tetap dapat diaudit.
"""

from __future__ import annotations

import posixpath
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .solidity import mask_comments

IMPORT_RE = re.compile(r"""\bimport\s+(?:[^;"']*?\bfrom\s+)?["']([^"']+)["']""")
# Folder yang tidak pernah berisi sumber tujuan import.
_IGNORED_DIRS = {"out", "cache", "artifacts", ".git", "typechain", "typechain-types", "coverage"}
# Pustaka hasil pemasangan: import di dalamnya tidak dianalisis (sudah diatur pustakanya sendiri).
_LIBRARY_DIRS = {"node_modules", "lib"}


def imports_of(source: str) -> list[str]:
    return IMPORT_RE.findall(mask_comments(source))


def _is_relative(target: str) -> bool:
    return target.startswith("./") or target.startswith("../")


def _prefix(target: str) -> str:
    """Bagian awal import yang diremap: `interfaces/` atau `@scope/paket/`."""
    parts = target.split("/")
    count = 2 if parts[0].startswith("@") and len(parts) > 2 else 1
    return "/".join(parts[:count]) + "/"


def _common_prefix_len(a: str, b: str) -> int:
    count = 0
    for x, y in zip(a.split("/"), b.split("/"), strict=False):
        if x != y:
            break
        count += 1
    return count


@dataclass
class ImportPlan:
    remappings: list[str] = field(default_factory=list)
    # berkas -> import yang tidak ditemukan
    unresolved: dict[str, list[str]] = field(default_factory=dict)
    # berkas yang dilewati dari kompilasi (import hilang, atau bergantung pada berkas tersebut)
    skipped: list[str] = field(default_factory=list)
    # berkas -> berkas proyek yang diimpornya (sudah diselesaikan)
    graph: dict[str, list[str]] = field(default_factory=dict)

    def summary(self) -> str:
        lines: list[str] = []
        if self.remappings:
            lines.append("Remapping otomatis:\n" + "\n".join(f"  {r}" for r in self.remappings))
        if self.skipped:
            missing = sorted({t for targets in self.unresolved.values() for t in targets})
            lines.append(
                f"{len(self.skipped)} berkas dilewati karena import berikut tidak ada di proyek:\n"
                + "\n".join(f"  {t}" for t in missing[:30])
                + ("\n  ..." if len(missing) > 30 else "")
            )
        return "\n".join(lines)


def _all_solidity(root: Path) -> set[str]:
    files: set[str] = set()
    for path in root.rglob("*.sol"):
        relative = path.relative_to(root)
        if path.is_file() and not ({p.lower() for p in relative.parts[:-1]} & _IGNORED_DIRS):
            files.add(relative.as_posix())
    return files


def _find_base(
    importer: str, target: str, files: set[str], by_suffix: dict[str, list[str]]
) -> str | None:
    """Folder dasar tempat `target` ditemukan; "" berarti root proyek."""
    directory = posixpath.dirname(importer)
    while True:
        candidate = posixpath.join(directory, target) if directory else target
        if candidate in files:
            return directory
        if not directory:
            break
        directory = posixpath.dirname(directory)
    matches = by_suffix.get(posixpath.basename(target), [])
    bases = [m[: -len(target) - 1] for m in matches if m.endswith("/" + target)]
    if not bases:
        return None
    # Paling dekat dengan berkas pengimpor, lalu yang paling pendek.
    return max(bases, key=lambda b: (_common_prefix_len(b, importer), -len(b)))


def plan_imports(root: Path) -> ImportPlan:
    files = _all_solidity(root)
    by_suffix: dict[str, list[str]] = defaultdict(list)
    for file in files:
        by_suffix[posixpath.basename(file)].append(file)

    plan = ImportPlan()
    votes: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))
    for file in sorted(files):
        if {p.lower() for p in file.split("/")[:-1]} & _LIBRARY_DIRS:
            continue
        text = (root / file).read_text(encoding="utf-8", errors="replace")
        resolved: list[str] = []
        for target in imports_of(text):
            if _is_relative(target):
                path = posixpath.normpath(posixpath.join(posixpath.dirname(file), target))
                if path in files:
                    resolved.append(path)
                else:
                    plan.unresolved.setdefault(file, []).append(target)
                continue
            base = _find_base(file, target, files, by_suffix)
            if base is None:
                plan.unresolved.setdefault(file, []).append(target)
                continue
            resolved.append(posixpath.join(base, target) if base else target)
            if base:
                context = file.split("/")[0] + "/" if "/" in file else ""
                votes[_prefix(target)][context][f"{base}/{_prefix(target)}"] += 1
        plan.graph[file] = resolved

    for prefix in sorted(votes):
        by_context = votes[prefix]
        overall: Counter[str] = Counter()
        for counter in by_context.values():
            overall.update(counter)
        default = overall.most_common(1)[0][0]
        plan.remappings.append(f"{prefix}={default}")
        for context in sorted(by_context):
            best = by_context[context].most_common(1)[0][0]
            if context and best != default:
                plan.remappings.append(f"{context}:{prefix}={best}")

    plan.skipped = _with_dependents(set(plan.unresolved), plan.graph)
    return plan


def _with_dependents(broken: set[str], graph: dict[str, list[str]]) -> list[str]:
    skipped = set(broken)
    changed = True
    while changed:
        changed = False
        for file, targets in graph.items():
            if file not in skipped and any(t in skipped for t in targets):
                skipped.add(file)
                changed = True
    return sorted(skipped)
