"""Tahap 1, prapemrosesan proyek: membuka arsip, memasang pustaka, dan menyiapkan Foundry.

Kode asli disimpan pada folder `original/` dan tidak pernah diubah. Seluruh PoC dan perbaikan
dikerjakan pada salinan di folder `workspace/`.
"""

from __future__ import annotations

import io
import re
import shutil
import subprocess
import tomllib
import zipfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from .foundry import POC_DIR, BuildOutcome, Forge, tail
from .imports import ImportPlan, plan_imports

FORGE_STD_URL = "https://github.com/foundry-rs/forge-std"
# v1.13.0 adalah versi terakhir yang menerima Solidity >=0.6.2; versi sesudahnya meminta
# >=0.8.13, sehingga PoC tidak dapat mengimpor kontrak lama (banyak proyek Web3Bugs 0.6/0.7).
FORGE_STD_VERSION = "v1.13.0"
# Folder hasil kerja mesin yang tidak ikut dalam salinan kode yang sudah diperbaiki.
ALWAYS_EXCLUDED = {"node_modules", "out", "cache", ".git"}


class UploadError(ValueError):
    """Arsip unggahan tidak dapat dipakai."""


@dataclass
class Workspace:
    original: Path
    root: Path
    generated: set[str] = field(default_factory=set)  # path relatif yang dibuat mesin
    imports: ImportPlan = field(default_factory=ImportPlan)

    @property
    def skipped(self) -> set[str]:
        """Berkas yang tidak dikompilasi karena import-nya tidak ada di proyek."""
        return set(self.imports.skipped)

    def export_excludes(self) -> set[str]:
        return ALWAYS_EXCLUDED | self.generated | {POC_DIR}


# Folder kode yang bukan folder induk proyek walaupun menjadi satu-satunya folder di arsip.
SOURCE_DIRS = {"src", "contracts"}


def _common_root(names: list[str]) -> str:
    """Folder induk tunggal di dalam arsip (website mengirim `<proyek>/...`)."""
    tops = {PurePosixPath(name).parts[0] for name in names if PurePosixPath(name).parts}
    has_root_files = any(len(PurePosixPath(n).parts) == 1 for n in names)
    if len(tops) != 1 or has_root_files:
        return ""
    top = next(iter(tops))
    return "" if top.lower() in SOURCE_DIRS else top


def extract_project(archive: bytes, target: Path) -> None:
    try:
        bundle = zipfile.ZipFile(io.BytesIO(archive))
    except zipfile.BadZipFile as error:
        raise UploadError("Arsip proyek bukan berkas ZIP yang valid.") from error
    names = [info.filename for info in bundle.infolist() if not info.is_dir()]
    if not any(name.lower().endswith(".sol") for name in names):
        raise UploadError("Arsip proyek tidak memuat berkas Solidity (.sol).")
    root = _common_root(names)
    target.mkdir(parents=True, exist_ok=True)
    base = target.resolve()
    for info in bundle.infolist():
        if info.is_dir():
            continue
        relative = PurePosixPath(info.filename)
        if root:
            relative = PurePosixPath(*relative.parts[1:])
        destination = (target / relative).resolve()
        if not destination.is_relative_to(base) or ".." in relative.parts:
            raise UploadError(f"Path berbahaya pada arsip: {info.filename}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(bundle.read(info))


def _run(command: list[str], cwd: Path, timeout_s: int) -> tuple[bool, str]:
    executable = shutil.which(command[0])
    if executable is None:
        return False, f"Perintah {command[0]} tidak ditemukan."
    try:
        done = subprocess.run(
            [executable, *command[1:]],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return False, f"{' '.join(command)} melewati batas waktu."
    return done.returncode == 0, f"{done.stdout}\n{done.stderr}".strip()


def ensure_forge_std(cache_dir: Path, timeout_s: int) -> Path:
    """forge-std dipakai PoC (Test.sol). Diunduh sekali dari repositori resmi Foundry."""
    target = cache_dir / f"forge-std-{FORGE_STD_VERSION}"
    if (target / "src" / "Test.sol").is_file():
        return target
    cache_dir.mkdir(parents=True, exist_ok=True)
    ok, output = _run(
        ["git", "clone", "--depth", "1", "--branch", FORGE_STD_VERSION, FORGE_STD_URL, str(target)],
        cache_dir,
        timeout_s,
    )
    if not ok:
        raise RuntimeError(f"Gagal mengunduh forge-std: {tail(output, 800)}")
    return target


def _source_dir(root: Path) -> str:
    for candidate in ("src", "contracts"):
        if (root / candidate).is_dir() and any((root / candidate).rglob("*.sol")):
            return candidate
    return "."


def _toml_list(items: list[str]) -> str:
    return (
        "["
        + ", ".join('"' + item.replace("\\", "/").replace('"', '\\"') + '"' for item in items)
        + "]"
    )


def _foundry_profile(root: Path) -> dict:
    try:
        config = tomllib.loads((root / "foundry.toml").read_text(encoding="utf-8"))
    except OSError, tomllib.TOMLDecodeError, UnicodeDecodeError:
        return {}
    # Notasi lama `[default]` masih dipakai sebagian proyek (mis. Backed Protocol).
    profile = config.get("profile", {}).get("default") or config.get("default") or {}
    return profile if isinstance(profile, dict) else {}


FORGE_STD_REMAPPING = "forge-std/=lib/forge-std/src/"


def ensure_forge_std_remapping(ws: Workspace) -> None:
    """PoC selalu meng-import "forge-std/Test.sol". Proyek Foundry yang `libs`-nya tidak memuat
    lib/ (mis. hanya node_modules) tidak menemukan forge-std, jadi remapping-nya ditambahkan."""
    profile = _foundry_profile(ws.root)
    libs = profile.get("libs", ["lib"])
    remappings = ws.root / "remappings.txt"
    declared = " ".join(str(x) for x in profile.get("remappings", []))
    if remappings.is_file():
        declared += remappings.read_text(encoding="utf-8", errors="replace")
    if "lib" in libs or "forge-std/" in declared:
        return
    if remappings.is_file():
        text = remappings.read_text(encoding="utf-8", errors="replace")
        separator = "" if text.endswith("\n") or not text else "\n"
        remappings.write_text(f"{text}{separator}{FORGE_STD_REMAPPING}\n", encoding="utf-8")
    else:
        remappings.write_text(f"{FORGE_STD_REMAPPING}\n", encoding="utf-8")
        ws.generated.add("remappings.txt")


def pinned_solc(root: Path) -> str | None:
    """Versi solc yang dikunci foundry.toml proyek (`solc_version`/`solc`), bila ada."""
    profile = _foundry_profile(root)
    version = profile.get("solc_version") or profile.get("solc")
    return str(version) if version else None


def foundry_skipped(root: Path) -> list[str]:
    """Berkas .sol proyek yang cocok dengan pola `skip` pada foundry.toml milik proyek."""
    patterns = _foundry_profile(root).get("skip", [])
    if not isinstance(patterns, list) or not patterns:
        return []
    matched = []
    for path in root.rglob("*.sol"):
        relative = PurePosixPath(path.relative_to(root).as_posix())
        if relative.parts[0] in ("node_modules", "lib"):
            continue
        if any(relative.full_match(str(pattern)) for pattern in patterns):
            matched.append(relative.as_posix())
    return sorted(matched)


def write_foundry_config(ws: Workspace) -> None:
    """Membuat foundry.toml untuk proyek non-Foundry (Hardhat, Brownie, Truffle, arsip lepas).

    Remapping dan daftar berkas yang dilewati diambil dari hasil penyelesaian import, karena
    konfigurasi alat lain (mis. brownie-config.yml) tidak dibaca oleh Foundry.
    """
    ws.imports = plan_imports(ws.root)
    if (ws.root / "foundry.toml").is_file():
        # Proyek Foundry memakai remapping miliknya sendiri (mis. ke lib/) yang tidak dibaca
        # modul imports, jadi berkas yang dilewati hanya yang tertulis pada `skip` miliknya.
        ws.imports.skipped = foundry_skipped(ws.root)
        ensure_forge_std_remapping(ws)
        return
    lines = [
        "[profile.default]",
        f'src = "{_source_dir(ws.root)}"',
        'out = "out"',
        'libs = ["node_modules", "lib"]',
        "auto_detect_solc = true",
    ]
    if ws.imports.remappings:
        lines.append(f"remappings = {_toml_list(ws.imports.remappings)}")
    if ws.imports.skipped:
        lines.append(f"skip = {_toml_list(ws.imports.skipped)}")
    (ws.root / "foundry.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    ws.generated.add("foundry.toml")


def _git_submodules(root: Path) -> list[tuple[str, str]]:
    gitmodules = root / ".gitmodules"
    if not gitmodules.is_file():
        return []
    text = gitmodules.read_text(encoding="utf-8", errors="replace")
    paths = re.findall(r"^\s*path\s*=\s*(.+?)\s*$", text, re.MULTILINE)
    urls = re.findall(r"^\s*url\s*=\s*(.+?)\s*$", text, re.MULTILINE)
    return list(zip(paths, urls, strict=False))


def install_libraries(ws: Workspace, forge_std: Path, timeout_s: int) -> list[str]:
    """Memasang pustaka proyek (npm dan submodule git) serta forge-std. Mengembalikan log."""
    log: list[str] = []
    if (ws.root / "package.json").is_file() and not (ws.root / "node_modules").is_dir():
        # Berkas kunci yang baru dibuat npm bukan milik pengguna, jadi tidak ikut diekspor.
        for lockfile in ("package-lock.json", "npm-shrinkwrap.json"):
            if not (ws.root / lockfile).exists():
                ws.generated.add(lockfile)
        ok, output = _run(
            ["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", "--legacy-peer-deps"],
            ws.root,
            timeout_s,
        )
        log.append(f"npm install: {'berhasil' if ok else 'gagal'}\n{tail(output, 1500)}")
    for path, url in _git_submodules(ws.root):
        target = ws.root / path
        if target.is_dir() and any(target.iterdir()):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        ok, output = _run(["git", "clone", "--depth", "1", url, str(target)], ws.root, timeout_s)
        log.append(f"git clone {url}: {'berhasil' if ok else 'gagal'}")
        if ok:
            ws.generated.add(PurePosixPath(path).as_posix())
    std_target = ws.root / "lib" / "forge-std"
    if not (std_target / "src" / "Test.sol").is_file():
        shutil.copytree(
            forge_std, std_target, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git")
        )
        ws.generated.add("lib/forge-std")
    return log


def prepare(
    archive: bytes, audit_dir: Path, forge: Forge, cache_dir: Path
) -> tuple[Workspace, BuildOutcome, list[str]]:
    original = audit_dir / "original"
    extract_project(archive, original)
    root = audit_dir / "workspace"
    shutil.copytree(original, root)
    ws = Workspace(original=original, root=root)
    forge_std = ensure_forge_std(cache_dir, forge.timeout_s)
    log = install_libraries(ws, forge_std, forge.timeout_s)
    # Setelah pustaka terpasang, agar import ke node_modules ikut terselesaikan.
    write_foundry_config(ws)
    if summary := ws.imports.summary():
        log.append(summary)
    return ws, forge.build(root), log


def export_copy(ws: Workspace, destination: Path) -> None:
    """Menyalin proyek hasil perbaikan tanpa berkas buatan mesin."""
    excludes = ws.export_excludes()

    def ignore(directory: str, names: list[str]) -> set[str]:
        relative = Path(directory).resolve().relative_to(ws.root.resolve()).as_posix()
        skipped = set()
        for name in names:
            path = name if relative == "." else f"{relative}/{name}"
            if path in excludes or name in ALWAYS_EXCLUDED:
                skipped.add(name)
        return skipped

    shutil.copytree(ws.root, destination, ignore=ignore, dirs_exist_ok=True)
    # Folder yang tinggal kosong (mis. lib/ setelah forge-std dikecualikan) tidak ikut.
    # Arsip ZIP unggahan tidak menyimpan folder kosong, jadi tidak ada milik pengguna yang hilang.
    for directory in sorted(destination.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def add_to_zip(
    bundle: zipfile.ZipFile,
    directory: Path,
    prefix: str = "",
    skip: Callable[[Path], bool] = lambda relative: False,
) -> None:
    """Memasukkan seluruh berkas `directory` ke arsip, kecuali yang `skip(path relatif)`."""
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if path.is_file() and not skip(relative):
            bundle.write(path, f"{prefix}{relative.as_posix()}")


def zip_directory(
    directory: Path, prefix: str = "", skip: Callable[[Path], bool] = lambda relative: False
) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as bundle:
        add_to_zip(bundle, directory, prefix, skip)
    return buffer.getvalue()
