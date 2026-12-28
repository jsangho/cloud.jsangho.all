"""번역 응답 파싱 — 길이가 어긋나면 하나도 붙이지 않는다."""

from __future__ import annotations

import pytest

from kayfabe.adapter.outbound.translation.llm_headline_translator import (
    parse_translations,
)


def test_parses_array_inside_text() -> None:
    text = 'Sure:\n["Bayley, 로잰 페레즈와 맞붙는다", "Logan Paul, 의료진 문제 폭로"]'
    assert parse_translations(text, expected=2) == [
        "Bayley, 로잰 페레즈와 맞붙는다",
        "Logan Paul, 의료진 문제 폭로",
    ]


def test_length_mismatch_drops_whole_batch() -> None:
    assert parse_translations('["하나"]', expected=2) == [None, None]


def test_garbage_and_blank_items() -> None:
    assert parse_translations("no json here", expected=1) == [None]
    assert parse_translations('["", "둘"]', expected=2) == [None, "둘"]


@pytest.mark.asyncio
async def test_glossary_reaches_prompt() -> None:
    from kayfabe.adapter.outbound.translation.llm_headline_translator import (
        LlmHeadlineTranslator,
    )

    seen: list[str] = []

    class _Gen:
        async def stream_generate(self, command):  # noqa: ANN001, ANN202
            seen.append(command.prompt)
            yield '["베일리, 경기 취소에 반응"]'

    out = await LlmHeadlineTranslator(_Gen()).translate(  # type: ignore[arg-type]
        ["Bayley reacts"], glossary={"Bayley": "베일리"}
    )
    assert out == ["베일리, 경기 취소에 반응"]
    assert "Bayley -> 베일리" in seen[0]
