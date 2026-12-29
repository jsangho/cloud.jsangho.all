"""대회 위키 요약기 — 가짜 생성기로 프롬프트와 후처리를 본다."""

from __future__ import annotations

import pytest

from kayfabe.adapter.outbound.translation.llm_event_wiki_summarizer import (
    MAX_INPUT_CHARS,
    LlmEventWikiSummarizer,
)


class _Gen:
    def __init__(self, reply: str = "", error: Exception | None = None) -> None:
        self.reply = reply
        self.error = error
        self.prompts: list[str] = []

    async def stream_generate(self, command):  # noqa: ANN001, ANN202
        self.prompts.append(command.prompt)
        if self.error is not None:
            raise self.error
        yield self.reply


@pytest.mark.asyncio
async def test_prompt_is_about_an_event_and_text_is_truncated() -> None:
    gen = _Gen("**WrestleMania 42**는 이틀짜리 대회다.")
    out = await LlmEventWikiSummarizer(gen, model="m").summarize(  # type: ignore[arg-type]
        "WrestleMania 42", "x" * (MAX_INPUT_CHARS + 10)
    )
    assert out == "WrestleMania 42는 이틀짜리 대회다."
    prompt = gen.prompts[0]
    assert "Event: WrestleMania 42" in prompt
    assert "Wrestler:" not in prompt
    assert "선수" not in prompt
    assert "x" * (MAX_INPUT_CHARS + 1) not in prompt


@pytest.mark.asyncio
async def test_failure_is_none() -> None:
    gen = _Gen(error=RuntimeError("429"))
    out = await LlmEventWikiSummarizer(gen, model="m").summarize("E", "t")  # type: ignore[arg-type]
    assert out is None


@pytest.mark.asyncio
async def test_english_only_reply_is_dropped() -> None:
    gen = _Gen("WrestleMania 42 was an event.")
    out = await LlmEventWikiSummarizer(gen, model="m").summarize("E", "t")  # type: ignore[arg-type]
    assert out is None
