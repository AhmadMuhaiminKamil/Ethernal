"""Tahap 2, pemeriksaan kode oleh agen dengan kerangka ReAct (subbab 3.2.3).

Satu putaran: LLM berpikir, memilih alat (tool call), lalu sistem menjalankan alat dan
mengirim hasilnya kembali sebagai pengamatan. Putaran berulang sampai agen memanggil
`submit_conclusion` atau batas langkah tercapai.

Dua penghematan token yang tidak mengubah hasil:
- Kategori tanpa kandidat kondisi 1 tidak diperiksa LLM, karena dugaan di luar kandidat
  selalu ditolak (`_parse_suspicions`).
- Pemanggilan alat yang sama persis tidak mengirim ulang isinya; hasil pertama masih ada
  di riwayat percakapan.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from . import prompts
from .activity import Emit, describe_call, emit_thought, silent
from .categories import Category, candidates
from .llm import ChatClient
from .solidity import ProjectIndex, normalize_path

MAX_CANDIDATES = 60
MAX_READ_LINES = 400
MAX_SEARCH_HITS = 60
NO_CANDIDATES = "dilewati: tidak ada fungsi yang memenuhi kondisi 1"


@dataclass(frozen=True)
class Suspicion:
    """Dugaan kerentanan: jenis, lokasi fungsi, dan alasan (kotak Susun dugaan)."""

    category: Category
    file: str
    line: int
    function: str
    reason: str
    evidence: str = ""


@dataclass
class AgentResult:
    suspicions: list[Suspicion]
    steps: int
    concluded: bool
    trace: list[str] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)  # dugaan di luar kandidat kondisi 1


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "find_candidate_functions",
            "description": "Mencari fungsi pada proyek yang memenuhi kondisi 1 (skenario) kategori yang sedang diperiksa. Mengembalikan lokasi dan tanda tangan fungsi.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_code",
            "description": "Membaca isi berkas Solidity proyek beserta nomor barisnya.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file": {"type": "string", "description": "Path berkas, mis. src/Token.sol"},
                    "start_line": {"type": "integer"},
                    "end_line": {"type": "integer"},
                },
                "required": ["file"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": "Mencari teks atau nama fungsi pada seluruh kode proyek. Mengembalikan baris yang cocok.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "regex": {"type": "boolean", "description": "true bila pattern adalah regex"},
                },
                "required": ["pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "submit_conclusion",
            "description": "Menyerahkan kesimpulan kategori ini. Kirim daftar kosong bila tidak ada dugaan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "suspicions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "file": {"type": "string"},
                                "line": {
                                    "type": "integer",
                                    "description": "Baris deklarasi fungsi",
                                },
                                "function": {"type": "string"},
                                "evidence": {
                                    "type": "string",
                                    "description": "Variabel atau pernyataan yang menjadi dasar dugaan",
                                },
                                "condition_answers": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "description": "Jawaban Ya/Tidak untuk setiap kondisi beserta alasannya",
                                },
                                "reason": {
                                    "type": "string",
                                    "description": "Alasan kode dianggap rentan",
                                },
                            },
                            "required": ["file", "line", "function", "reason"],
                        },
                    }
                },
                "required": ["suspicions"],
            },
        },
    },
]


class AgentTools:
    def __init__(self, index: ProjectIndex, category: Category) -> None:
        self.index = index
        self.category = category
        self._answered: set[str] = set()  # pemanggilan alat yang hasilnya sudah dikirim

    def find_candidate_functions(self) -> str:
        found = candidates(self.category, self.index.functions)
        if not found:
            return "Tidak ada fungsi yang memenuhi kondisi 1."
        lines = [f"{fn.location}  {fn.signature()}" for fn in found[:MAX_CANDIDATES]]
        if len(found) > MAX_CANDIDATES:
            lines.append(
                f"... dan {len(found) - MAX_CANDIDATES} fungsi lain (persempit dengan search_code)."
            )
        return "\n".join(lines)

    def read_code(
        self, file: str, start_line: int | None = None, end_line: int | None = None
    ) -> str:
        source = self.index.sources.get(normalize_path(file))
        if source is None:
            return f"Berkas {file} tidak ada. Berkas yang tersedia: {', '.join(self.index.sources)}"
        lines = source.splitlines()
        start = max(1, start_line or 1)
        end = min(len(lines), end_line or start + MAX_READ_LINES - 1, start + MAX_READ_LINES - 1)
        body = "\n".join(f"{n:>5} | {lines[n - 1]}" for n in range(start, end + 1))
        more = f"\n(berkas berlanjut sampai baris {len(lines)})" if end < len(lines) else ""
        return body + more

    def search_code(self, pattern: str, regex: bool = False) -> str:
        try:
            matcher = re.compile(pattern if regex else re.escape(pattern), re.IGNORECASE)
        except re.error as error:
            return f"Regex tidak valid: {error}"
        hits = [
            f"{file}:{number}: {text.strip()}"
            for file, source in self.index.sources.items()
            for number, text in enumerate(source.splitlines(), start=1)
            if matcher.search(text)
        ]
        if not hits:
            return "Tidak ada baris yang cocok."
        extra = (
            f"\n... dan {len(hits) - MAX_SEARCH_HITS} baris lain"
            if len(hits) > MAX_SEARCH_HITS
            else ""
        )
        return "\n".join(hits[:MAX_SEARCH_HITS]) + extra

    def execute(self, name: str, arguments: dict) -> str:
        key = f"{name}:{json.dumps(arguments, sort_keys=True)}"
        if key in self._answered:
            return (
                "Pemanggilan ini sama persis dengan sebelumnya; hasilnya ada di pengamatan di atas."
            )
        self._answered.add(key)
        try:
            if name == "find_candidate_functions":
                return self.find_candidate_functions()
            if name == "read_code":
                return self.read_code(
                    arguments["file"], arguments.get("start_line"), arguments.get("end_line")
                )
            if name == "search_code":
                return self.search_code(arguments["pattern"], bool(arguments.get("regex", False)))
        except (KeyError, TypeError, ValueError) as error:
            return f"Argumen alat tidak valid: {error}"
        return f"Alat {name} tidak dikenal."


def _parse_suspicions(
    arguments: dict, index: ProjectIndex, category: Category
) -> tuple[list[Suspicion], list[str]]:
    """Dugaan agen yang sah, serta dugaan yang ditolak karena tidak lolos kondisi 1.

    Kondisi 1 (skenario, Tabel 3.2) diperiksa secara statis. Agen hanya boleh menilai kondisi
    berikutnya pada kandidat itu, sehingga dugaan di luar kandidat dibuang di sini.
    """
    allowed = {(fn.file, fn.line) for fn in candidates(category, index.functions)}
    result: list[Suspicion] = []
    rejected: list[str] = []
    for item in arguments.get("suspicions") or []:
        try:
            file = normalize_path(item["file"])
            line = int(item["line"])
        except KeyError, TypeError, ValueError:
            continue
        if file not in index.sources:
            rejected.append(f"{file}:{line} (berkas tidak dikenal)")
            continue
        function = index.function_at(file, line)
        if function is None or (function.file, function.line) not in allowed:
            name = function.name if function else str(item.get("function") or "?")
            rejected.append(f"{file}:{line} {name} (tidak lolos kondisi 1)")
            continue
        result.append(
            Suspicion(
                category=category,
                file=file,
                line=function.line,
                function=str(item.get("function") or function.name),
                reason=str(item.get("reason", "")).strip(),
                evidence="\n".join(
                    [str(item.get("evidence", ""))]
                    + [str(a) for a in item.get("condition_answers") or []]
                ).strip(),
            )
        )
    return result, rejected


def _conclusion_note(suspicions: list[Suspicion], rejected: list[str]) -> tuple[str, str]:
    title = f"Suspicions recorded: {len(suspicions)}" if suspicions else "No suspicions"
    lines = [f"{s.file}:{s.line} {s.function}\n{s.reason}" for s in suspicions]
    lines += [f"Removed, not a candidate function: {item}" for item in rejected]
    return title, "\n\n".join(lines)


def investigate(
    category: Category,
    index: ProjectIndex,
    client: ChatClient,
    max_steps: int,
    emit: Emit = silent,
) -> AgentResult:
    if not candidates(category, index.functions):
        emit("system", "No candidate functions, LLM not called", "")
        return AgentResult([], 0, True, [NO_CANDIDATES])
    tools = AgentTools(index, category)
    messages: list[dict] = [
        {"role": "system", "content": prompts.AGENT_SYSTEM},
        {"role": "user", "content": prompts.agent_task(category, list(index.sources))},
    ]
    trace: list[str] = []
    for step in range(1, max_steps + 1):
        if step == max_steps:
            # Tanpa kesimpulan, seluruh pemeriksaan kategori ini terbuang.
            messages.append({"role": "user", "content": prompts.AGENT_LAST_STEP})
        reply = client.chat(messages, TOOLS)
        messages.append(reply)
        emit_thought(emit, reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            messages.append({"role": "user", "content": prompts.AGENT_NUDGE})
            continue
        for call in calls:
            name = call["function"]["name"]
            try:
                arguments = json.loads(call["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                arguments = {}
            trace.append(f"{step}: {name}")
            emit("act", describe_call(name, arguments), "")
            if name == "submit_conclusion":
                suspicions, rejected = _parse_suspicions(arguments, index, category)
                emit("observe", *_conclusion_note(suspicions, rejected))
                return AgentResult(suspicions, step, True, trace, rejected)
            observation = tools.execute(name, arguments)
            emit(
                "observe",
                f"Tool result received, lines: {len(observation.splitlines())}",
                observation,
            )
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": observation})
    return AgentResult([], max_steps, False, trace)
