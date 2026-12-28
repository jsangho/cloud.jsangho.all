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


@pytest.mark.asyncio
async def test_retries_after_rate_limit_then_gives_up() -> None:
    from kayfabe.adapter.outbound.translation.llm_headline_translator import (
        LlmHeadlineTranslator,
    )

    calls: list[int] = []
    slept: list[float] = []

    class _Flaky:
        async def stream_generate(self, command):  # noqa: ANN001, ANN202
            calls.append(1)
            if len(calls) < 2:
                raise RuntimeError("429 Too Many Requests")
            yield '["번역"]'

    async def _sleep(seconds: float) -> None:
        slept.append(seconds)

    ok = await LlmHeadlineTranslator(_Flaky(), sleep=_sleep).translate(["x"])  # type: ignore[arg-type]
    assert ok == ["번역"] and len(calls) == 2 and len(slept) == 1

    class _Down:
        async def stream_generate(self, command):  # noqa: ANN001, ANN202
            raise RuntimeError("429")
            yield ""  # pragma: no cover

    slept.clear()
    out = await LlmHeadlineTranslator(_Down(), sleep=_sleep).translate(["a", "b"])  # type: ignore[arg-type]
    assert out == [None, None] and len(slept) == 2


def test_number_changes_are_rejected() -> None:
    from kayfabe.adapter.outbound.translation.llm_headline_translator import (
        keeps_numbers,
    )

    assert not keeps_numbers(
        "WWE SmackDown Results 12/25/26", "WWE SmackDown 결과 12/26/27"
    )
    assert keeps_numbers(
        "WWE SmackDown Results 12/25/26", "WWE SmackDown 결과 12/25/26"
    )
    assert keeps_numbers("Paige names Rhea Ripley", "페이지, 리아 리플리 지명")
    assert not keeps_numbers("Top 10 moments of 2026", "2026년 명장면")


def test_korean_dates_still_pass_number_check() -> None:
    from kayfabe.adapter.outbound.translation.llm_headline_translator import (
        keeps_numbers,
    )

    assert keeps_numbers("Results 12/25/26", "결과 2026년 12월 25일")
    assert not keeps_numbers("Results 12/25/26", "결과 2027년 12월 26일")
