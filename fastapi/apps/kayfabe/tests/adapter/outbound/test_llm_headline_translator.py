"""번역 응답 파싱 — 길이가 어긋나면 하나도 붙이지 않는다."""

from __future__ import annotations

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
