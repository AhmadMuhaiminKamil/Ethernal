from pathlib import Path

from ethernal_engine.activity import LIVE_TAIL_CHARS, describe_call, shorten, thought_of
from ethernal_engine.llm import collect_stream
from ethernal_engine.pipeline import AuditJob, run_audit

from .fakes import FakeClient, FakeForge
from .test_pipeline_api import ARCHIVE, make_deps


def run(tmp_path: Path, **deps_options) -> dict:
    job = AuditJob(id="a", project_name="token-uji", audit_dir=tmp_path / "work" / "a")
    run_audit(job, ARCHIVE, make_deps(tmp_path, **deps_options))
    assert job.error is None
    return job.snapshot()


def test_activities_follow_the_audit_in_order(tmp_path: Path) -> None:
    activities = run(tmp_path)["activities"]
    assert [a["id"] for a in activities] == list(range(1, len(activities) + 1))
    assert [a["stage"] for a in activities] == sorted(a["stage"] for a in activities)
    assert {a["stage"] for a in activities} == {1, 2, 3, 4, 5}

    titles = [a["title"] for a in activities]
    start = titles.index("Category 10 of 10: Unauthorized Transfer")
    assert [(a["kind"], a["title"]) for a in activities[start + 1 : start + 7]] == [
        ("think", "LLM reasoning"),
        ("act", "Find candidate functions"),
        ("observe", "Tool result received, lines: 1"),
        ("think", "LLM reasoning"),
        ("act", "Submit conclusion"),
        ("observe", "Suspicions recorded: 1"),
    ]
    for title in (
        "PoC succeeded: suspicion proven",
        "Fix successful: the same PoC no longer succeeds",
        "Write the explanation for finding 1",
        "Report completed",
    ):
        assert title in titles


def test_groups_split_categories_suspicions_and_findings(tmp_path: Path) -> None:
    groups = [(a["stage"], a["title"]) for a in run(tmp_path)["activities"] if a["kind"] == "group"]
    assert [title for stage, title in groups if stage == 2][:1] == [
        "Category 1 of 10: Approval Not Cleared"
    ]
    assert len(groups) == 10 + 1 + 1  # kategori, dugaan, temuan
    assert groups[-2:] == [
        (3, "Suspicion 1 of 1: Unauthorized Transfer"),
        (4, "Finding 1 of 1: Unauthorized Transfer"),
    ]


def test_failed_fix_is_visible(tmp_path: Path) -> None:
    client = FakeClient(fix_edit={"file": "src/Token.sol", "search": "tidak ada", "replace": "x"})
    titles = [a["title"] for a in run(tmp_path, client=client)["activities"]]
    assert titles.count("The code change from the LLM could not be applied") == 3
    assert "Fix not successful, the finding is still reported" in titles


def test_compile_failure_is_visible(tmp_path: Path) -> None:
    activities = run(tmp_path, forge=FakeForge(fail_build="ParserError"))["activities"]
    assert activities[-1]["title"] == "Build failed, audit stopped"


def test_live_thought_shows_the_tail_and_clears_after_a_step(tmp_path: Path) -> None:
    job = AuditJob(id="a", project_name="x", audit_dir=tmp_path)
    assert job.snapshot()["liveThought"] is None
    job.stream("")
    assert job.snapshot()["liveThought"] == ""
    job.stream("a" * LIVE_TAIL_CHARS)
    job.stream("akhir")
    assert job.snapshot()["liveThought"].endswith("akhir")
    assert len(job.snapshot()["liveThought"]) == LIVE_TAIL_CHARS
    job.stream("")  # permintaan berikutnya mulai dari awal
    assert job.snapshot()["liveThought"] == ""
    job.emit("think", "LLM reasoning", "isi")
    assert job.snapshot()["liveThought"] is None


def test_stream_sends_reasoning_and_text_as_it_arrives() -> None:
    received: list[str] = []
    collect_stream(
        [
            'data: {"choices": [{"delta": {"reasoning_content": "pikir"}}]}',
            'data: {"choices": [{"delta": {"content": "jawab"}, "finish_reason": "stop"}]}',
            "data: [DONE]",
        ],
        received.append,
    )
    assert received == ["pikir", "jawab"]


def test_helpers() -> None:
    assert describe_call("read_code", {"file": "src/A.sol", "start_line": 1, "end_line": 9}) == (
        "Read src/A.sol, lines 1 to 9"
    )
    assert thought_of({"content": "jawaban akhir"}) == ""  # jawaban, bukan penalaran
    assert thought_of({"content": "cari dulu", "tool_calls": [{}]}) == "cari dulu"
    assert shorten("abcdef", 3) == "abc …"
