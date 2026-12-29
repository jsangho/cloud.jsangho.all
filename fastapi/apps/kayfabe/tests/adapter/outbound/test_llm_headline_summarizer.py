"""LLM 기사 요약기 — 가짜 생성기로 프롬프트와 후처리를 본다."""

from __future__ import annotations

import pytest

from kayfabe.adapter.outbound.translation.llm_headline_summarizer import (
    MAX_INPUT_CHARS,
    LlmHeadlineSummarizer,
)


class _Gen:
    def __init__(self, reply: str = "", error: Exception | None = None) -> None:
        self.reply = reply
        self.error = error
        self.prompts: list[str] = []
        self.models: list[str | None] = []

    async def stream_generate(self, command):  # noqa: ANN001, ANN202
        self.prompts.append(command.prompt)
        self.models.append(command.model)
        if self.error is not None:
            raise self.error
        yield self.reply


@pytest.mark.asyncio
async def test_truncates_input_and_normalizes_output() -> None:
    gen = _Gen("**요약**\n* 946이 이겼다\n* Fatu 복귀")
    summarizer = LlmHeadlineSummarizer(gen, model="m-1")  # type: ignore[arg-type]

    out = await summarizer.summarize("Raw results", "x" * (MAX_INPUT_CHARS + 500))

    assert out == "- 요약\n- 946이 이겼다\n- Fatu 복귀"
    assert gen.models == ["m-1"]
    assert "x" * MAX_INPUT_CHARS in gen.prompts[0]
    assert "x" * (MAX_INPUT_CHARS + 1) not in gen.prompts[0]
    assert summarizer.model_name == "m-1"


@pytest.mark.asyncio
async def test_call_failure_is_none() -> None:
    gen = _Gen(error=RuntimeError("429"))
    out = await LlmHeadlineSummarizer(gen, model="m").summarize("t", "body")  # type: ignore[arg-type]
    assert out is None
