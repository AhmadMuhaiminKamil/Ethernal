"""Catatan aktivitas audit yang tampil langsung di website: apa yang dipikirkan dan dilakukan LLM.

Catatan ini hanya menyalin yang sudah terjadi. Isi perintah untuk LLM dan jumlah permintaannya
tidak berubah. Judulnya berbahasa Inggris agar seragam dengan penalaran asli LLM.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

# Istilah yang sama dengan flowchart pemeriksaan kode: berpikir, bertindak, mengamati.
# "system" adalah keputusan program tanpa LLM, misalnya hasil kompilasi dan eksekusi PoC.
# "group" membuka kelompok baru pada satu tahap: satu kategori, satu dugaan, atau satu temuan.
ActivityKind = Literal["think", "act", "observe", "system", "group"]
Emit = Callable[[ActivityKind, str, str], None]

MAX_DETAIL_CHARS = 4000  # rincian yang lebih panjang dipotong agar potret tetap ringan
MAX_OBSERVATION_CHARS = 1200  # hasil alat hanya perlu cuplikan
LIVE_TAIL_CHARS = 600  # bagian akhir penalaran yang sedang ditulis LLM


def silent(kind: ActivityKind, title: str, detail: str = "") -> None:
    """Dipakai bila aktivitas tidak perlu ditampilkan (mis. pengujian satu fungsi)."""


def shorten(text: str, limit: int = MAX_DETAIL_CHARS) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit].rstrip() + " …"


def thought_of(reply: dict) -> str:
    """Penalaran LLM pada satu jawaban; bila tidak ada, teks yang menyertai pemanggilan alat."""
    reasoning = str(reply.get("reasoning_content") or "").strip()
    if reasoning:
        return reasoning
    return str(reply.get("content") or "").strip() if reply.get("tool_calls") else ""


def emit_thought(emit: Emit, reply: dict) -> None:
    if thought := thought_of(reply):
        emit("think", "LLM reasoning", thought)


def describe_call(name: str, arguments: dict) -> str:
    """Kalimat singkat untuk satu pemanggilan alat."""
    if name == "find_candidate_functions":
        return "Find candidate functions"
    if name == "read_code":
        text = f"Read {arguments.get('file', 'file')}"
        start, end = arguments.get("start_line"), arguments.get("end_line")
        if start and end:
            return f"{text}, lines {start} to {end}"
        return f"{text}, from line {start}" if start else text
    if name == "search_code":
        return f"Search “{arguments.get('pattern', '')}” in the project code"
    if name == "submit_conclusion":
        return "Submit conclusion"
    return f"Call tool {name}"
