"""Klien LLM DeepSeek V4.1 Flash (API format OpenAI, model `deepseek-flash`).

Pada mode berpikir dengan alat, `reasoning_content` setiap jawaban harus dikirim kembali pada
permintaan berikutnya. Karena itu pesan asisten disusun utuh dari stream, termasuk penalarannya.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Protocol

import httpx

Message = dict


class ChatClient(Protocol):
    def chat(self, messages: list[Message], tools: list[dict] | None = None) -> Message: ...


class LlmError(RuntimeError):
    pass


@dataclass
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    requests: int = 0
    fallbacks: int = 0  # permintaan yang diulang tanpa penalaran karena proxy memutusnya

    def add(self, usage: dict | None) -> None:
        self.requests += 1
        if usage:
            self.prompt_tokens += int(usage.get("prompt_tokens", 0))
            self.completion_tokens += int(usage.get("completion_tokens", 0))


@dataclass
class DeepSeekClient:
    api_key: str
    model: str = "deepseek-flash"
    base_url: str = "https://api.deepseek.com"
    reasoning_effort: str = "high"
    # Batas diam antar-potongan stream (bukan batas total): penalaran panjang tetap diizinkan.
    timeout_s: float = 300.0
    # Batas panjang jawaban termasuk penalaran. 99,9% jawaban pada pengujian di bawah 97 ribu token;
    # tanpa batas, jawaban yang berulang tanpa henti berjalan sampai batas penyedia (393 ribu token).
    max_tokens: int = 100_000
    max_retries: int = 4
    # Bila proxy memutus permintaan karena penalaran tersembunyi terlalu lama (tidak ada teks
    # dalam beberapa detik), permintaan yang sama diulang dengan penalaran dimatikan.
    thinking_fallback: bool = True
    usage: Usage = field(default_factory=Usage)
    # Dipanggil dengan "" saat permintaan dimulai, lalu dengan setiap potongan teks yang tiba.
    on_text: Callable[[str], None] | None = None

    def _body(self, messages: list[Message], tools: list[dict] | None, thinking: bool) -> dict:
        body: dict = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "max_tokens": self.max_tokens,
            "stream_options": {"include_usage": True},
        }
        if thinking:
            body["reasoning_effort"] = self.reasoning_effort
        else:
            body["thinking"] = {"type": "disabled"}
        if tools:
            body["tools"] = tools
        return body

    def chat(self, messages: list[Message], tools: list[dict] | None = None) -> Message:
        """Memakai streaming agar proxy (mis. Cloudflare, batas ~100 detik tanpa data) tidak
        memutus permintaan yang penalarannya lama."""
        headers = {"Authorization": f"Bearer {self.api_key}"}
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        timeout = httpx.Timeout(self.timeout_s, connect=30.0)
        thinking = True
        last_error = ""
        for attempt in range(self.max_retries):
            if self.on_text:
                self.on_text("")
            body = self._body(messages, tools, thinking)
            try:
                with httpx.stream(
                    "POST", url, json=body, headers=headers, timeout=timeout
                ) as response:
                    if response.status_code == 200:
                        return self._read(response)
                    response.read()
                    last_error = f"HTTP {response.status_code}: {response.text[:300]}"
                    if response.status_code not in RETRY_STATUSES:
                        break
            except (httpx.HTTPError, LlmStreamError) as error:
                last_error = str(error) or error.__class__.__name__
            if thinking and self.thinking_fallback and is_thinking_timeout(last_error):
                thinking = False
                self.usage.fallbacks += 1
                continue  # langsung ulang tanpa penalaran, tidak perlu menunggu
            time.sleep(2**attempt)
        raise LlmError(f"Permintaan ke DeepSeek gagal. {last_error}")

    def _read(self, response: httpx.Response) -> Message:
        if "text/event-stream" not in response.headers.get("content-type", ""):
            # Server yang mengabaikan `stream` mengembalikan JSON biasa.
            payload = json.loads(response.read())
            self.usage.add(payload.get("usage"))
            return payload["choices"][0]["message"]
        message, usage = collect_stream(response.iter_lines(), self.on_text)
        self.usage.add(usage)
        return message


# 408/429/5xx serta 520-524 (galat Cloudflare di depan proxy) layak dicoba ulang.
RETRY_STATUSES = {408, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524}


class LlmStreamError(RuntimeError):
    """Stream berakhir tanpa jawaban yang utuh."""


def is_thinking_timeout(error: str) -> bool:
    """Galat proxy yang memutus permintaan karena belum ada teks jawaban."""
    lowered = error.lower()
    return "attempt_timeout" in lowered or "tidak merespons" in lowered


def collect_stream(
    lines: Iterable[str], on_text: Callable[[str], None] | None = None
) -> tuple[Message, dict | None]:
    """Menyusun pesan assistant (isi, reasoning_content, tool_calls) dari potongan SSE."""
    content: list[str] = []
    reasoning: list[str] = []
    calls: dict[int, dict] = {}
    usage: dict | None = None
    finished = False
    for raw in lines:
        line = raw.strip()
        if not line.startswith("data:"):
            continue  # baris kosong atau komentar keep-alive (": ping")
        data = line[5:].strip()
        if data == "[DONE]":
            finished = True
            break
        chunk = json.loads(data)
        if chunk.get("error"):
            raise LlmStreamError(f"Galat dari server: {chunk['error']}")
        usage = chunk.get("usage") or usage
        for choice in chunk.get("choices") or []:
            delta = choice.get("delta") or {}
            content.append(delta.get("content") or "")
            reasoning.append(delta.get("reasoning_content") or "")
            if on_text and (text := reasoning[-1] or content[-1]):
                on_text(text)
            for part in delta.get("tool_calls") or []:
                call = calls.setdefault(
                    part.get("index", 0),
                    {"id": "", "type": "function", "function": {"name": "", "arguments": ""}},
                )
                call["id"] = part.get("id") or call["id"]
                function = part.get("function") or {}
                call["function"]["name"] += function.get("name") or ""
                call["function"]["arguments"] += function.get("arguments") or ""
            if choice.get("finish_reason"):
                finished = True
    if not finished:
        raise LlmStreamError("Stream terputus sebelum jawaban selesai.")
    message: Message = {"role": "assistant", "content": "".join(content)}
    if any(reasoning):
        message["reasoning_content"] = "".join(reasoning)
    if calls:
        message["tool_calls"] = [calls[i] for i in sorted(calls)]
    return message, usage


_CODE_BLOCK_RE = re.compile(r"```([A-Za-z]*)\s*\n(.*?)```", re.DOTALL)


def code_block(text: str | None, language: str) -> str | None:
    """Isi blok kode terakhir berbahasa `language` (atau tanpa bahasa) pada jawaban LLM."""
    if not text:
        return None
    blocks = [body for lang, body in _CODE_BLOCK_RE.findall(text) if lang.lower() in {language, ""}]
    return blocks[-1].strip() if blocks else None
