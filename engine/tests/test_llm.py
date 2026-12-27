import json
from pathlib import Path

import pytest

from ethernal_engine import prompts
from ethernal_engine.llm import DeepSeekClient, LlmError, LlmStreamError, collect_stream
from ethernal_engine.pipeline import AuditJob, run_audit

from .fakes import FakeClient
from .test_pipeline_api import ARCHIVE, make_deps


def sse(*chunks: dict) -> list[str]:
    lines = [": ping", ""]
    for chunk in chunks:
        lines += [f"data: {json.dumps(chunk)}", ""]
    return [*lines, "data: [DONE]"]


def test_collect_stream_joins_content_reasoning_and_tool_calls() -> None:
    lines = sse(
        {"choices": [{"delta": {"reasoning_content": "pikir "}}]},
        {"choices": [{"delta": {"reasoning_content": "lagi"}}]},
        {
            "choices": [
                {
                    "delta": {
                        "tool_calls": [
                            {
                                "index": 0,
                                "id": "call-1",
                                "type": "function",
                                "function": {"name": "read_code", "arguments": '{"file": "A'},
                            }
                        ]
                    }
                }
            ]
        },
        {
            "choices": [
                {"delta": {"tool_calls": [{"index": 0, "function": {"arguments": '.sol"}'}}]}}
            ]
        },
        {"choices": [{"delta": {}, "finish_reason": "tool_calls"}], "usage": {"prompt_tokens": 9}},
    )
    message, usage = collect_stream(lines)
    assert message == {
        "role": "assistant",
        "content": "",
        "reasoning_content": "pikir lagi",
        "tool_calls": [
            {
                "id": "call-1",
                "type": "function",
                "function": {"name": "read_code", "arguments": '{"file": "A.sol"}'},
            }
        ],
    }
    assert usage == {"prompt_tokens": 9}


def test_collect_stream_plain_answer_without_reasoning() -> None:
    lines = sse(
        {"choices": [{"delta": {"content": "Hal"}}]},
        {"choices": [{"delta": {"content": "o"}, "finish_reason": "stop"}]},
    )
    message, _ = collect_stream(lines)
    assert message == {"role": "assistant", "content": "Halo"}


def test_collect_stream_rejects_truncated_stream() -> None:
    with pytest.raises(LlmStreamError):
        collect_stream(['data: {"choices": [{"delta": {"content": "setengah"}}]}'])


class PocFailingClient(FakeClient):
    """Permintaan PoC selalu gagal (mis. HTTP 524 dari proxy) walau sudah dicoba ulang."""

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        if messages[0]["content"] == prompts.POC_SYSTEM:
            self.calls.append("poc")
            raise LlmError("Permintaan ke DeepSeek gagal. HTTP 524")
        return super().chat(messages, tools)


def test_llm_failure_on_one_poc_does_not_abort_audit(tmp_path: Path) -> None:
    client = PocFailingClient()
    deps = make_deps(tmp_path, client=client)
    job = AuditJob(id="l1", project_name="token-uji", audit_dir=tmp_path / "work" / "l1")
    run_audit(job, ARCHIVE, deps)

    assert job.error is None
    snapshot = job.snapshot()
    assert snapshot["outcome"] == "completed"
    assert snapshot["report"]["findings"] == []
    [poc] = job.log["poc"]
    assert poc["kelompok"] == "tidak-dapat-diverifikasi"
    assert "HTTP 524" in poc["keluaran"]


class FakeStream:
    """Pengganti httpx.stream: setiap panggilan memakai baris SSE berikutnya."""

    def __init__(self, scripts: list[list[str]]) -> None:
        self.scripts = scripts
        self.bodies: list[dict] = []

    def __call__(self, method, url, json=None, **kwargs):
        self.bodies.append(json or {})
        lines = self.scripts[len(self.bodies) - 1]

        class Response:
            status_code = 200
            headers = {"content-type": "text/event-stream"}

            def iter_lines(self):
                return iter(lines)

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        return Response()


def test_proxy_timeout_retries_once_without_thinking(monkeypatch) -> None:
    from ethernal_engine import llm

    timeout = [
        'data: {"error": {"message": "Upstream tidak merespons dalam 20 dtk.", "type": "attempt_timeout"}}'
    ]
    answer = sse({"choices": [{"delta": {"content": "PoC"}, "finish_reason": "stop"}]})
    fake = FakeStream([timeout, answer])
    monkeypatch.setattr(llm.httpx, "stream", fake)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    client = llm.DeepSeekClient(api_key="k", base_url="https://proxy.test/v1")

    assert client.chat([{"role": "user", "content": "tulis PoC"}])["content"] == "PoC"
    first, second = fake.bodies
    assert first["reasoning_effort"] == "high" and "thinking" not in first
    assert second["thinking"] == {"type": "disabled"} and "reasoning_effort" not in second
    assert client.usage.fallbacks == 1


def test_fallback_can_be_disabled(monkeypatch) -> None:
    from ethernal_engine import llm

    timeout = ['data: {"error": {"type": "attempt_timeout"}}']
    fake = FakeStream([timeout] * 2)
    monkeypatch.setattr(llm.httpx, "stream", fake)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    client = llm.DeepSeekClient(api_key="k", thinking_fallback=False, max_retries=2)

    with pytest.raises(LlmError):
        client.chat([{"role": "user", "content": "x"}])
    assert all("reasoning_effort" in body for body in fake.bodies)
    assert client.usage.fallbacks == 0


def test_answer_length_is_capped() -> None:
    body = DeepSeekClient(api_key="k")._body([{"role": "user", "content": "x"}], None, True)
    assert body["max_tokens"] == 100_000
