"""선수 위키 요약기 — 가짜 생성기로 프롬프트와 후처리를 본다."""

from __future__ import annotations

import pytest

from kayfabe.adapter.outbound.translation.llm_wrestler_wiki_summarizer import (
    MAX_INPUT_CHARS,
    LlmWrestlerWikiSummarizer,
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
async def test_prompt_has_name_and_truncated_text() -> None:
    gen = _Gen("**Penta**는 멕시코 선수다.")
    out = await LlmWrestlerWikiSummarizer(gen, model="m").summarize(  # type: ignore[arg-type]
        "Penta", "x" * (MAX_INPUT_CHARS + 10)
    )
    assert out == "Penta는 멕시코 선수다."
    assert "Wrestler: Penta" in gen.prompts[0]
    assert "x" * (MAX_INPUT_CHARS + 1) not in gen.prompts[0]


@pytest.mark.asyncio
async def test_failure_is_none() -> None:
    gen = _Gen(error=RuntimeError("429"))
    out = await LlmWrestlerWikiSummarizer(gen, model="m").summarize("P", "t")  # type: ignore[arg-type]
    assert out is None
