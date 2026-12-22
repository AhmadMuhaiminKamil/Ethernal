"""Pengaturan mesin, dibaca dari variabel lingkungan dan berkas engine/.env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parents[2]
ETHERNAL_ROOT = ENGINE_ROOT.parent

# Batas dari rancangan (subbab 3.2.5): perbaikan paling banyak tiga kali percobaan.
MAX_FIX_ATTEMPTS = 3
# Penulisan PoC paling banyak tiga kali percobaan (subbab 3.2.4), hanya bila assertion belum sempat diperiksa.
MAX_POC_ATTEMPTS = 3
# Temuan yang lolos PoC dinilai ulang dua kali dan dilaporkan hanya bila keduanya menerima.
REVIEW_COUNT = 2


def load_dotenv(path: Path) -> None:
    """Memuat KEY=VALUE dari berkas .env tanpa menimpa variabel yang sudah diatur."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    deepseek_api_key: str
    deepseek_model: str
    deepseek_base_url: str
    reasoning_effort: str
    thinking_fallback: bool
    forge_bin: str
    history_dir: Path
    work_dir: Path
    cache_dir: Path
    host: str
    port: int
    max_agent_steps: int = 24
    command_timeout_s: int = 900
    # Pemeriksaan ulang temuan oleh LLM setelah PoC; tetap mati sampai hasilnya teruji.
    review_findings: bool = True

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv(ENGINE_ROOT / ".env")
        env = os.environ.get
        return cls(
            deepseek_api_key=env("DEEPSEEK_API_KEY", ""),
            deepseek_model=env("DEEPSEEK_MODEL", "deepseek-flash"),
            deepseek_base_url=env("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            reasoning_effort=env("DEEPSEEK_REASONING_EFFORT", "high"),
            thinking_fallback=env("DEEPSEEK_THINKING_FALLBACK", "true").lower() != "false",
            forge_bin=env("FORGE_BIN", "forge"),
            history_dir=Path(env("ETHERNAL_HISTORY_DIR", str(ETHERNAL_ROOT / "riwayat"))),
            work_dir=Path(env("ETHERNAL_WORK_DIR", str(ENGINE_ROOT / ".work"))),
            cache_dir=Path(env("ETHERNAL_CACHE_DIR", str(ENGINE_ROOT / ".cache"))),
            host=env("ENGINE_HOST", "127.0.0.1"),
            port=int(env("ENGINE_PORT", "8000")),
            review_findings=env("ETHERNAL_REVIEW_FINDINGS", "true").lower() != "false",
        )
