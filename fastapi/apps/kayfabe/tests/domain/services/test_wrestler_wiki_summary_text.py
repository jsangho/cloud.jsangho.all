"""선수 위키 요약 다듬기."""

from __future__ import annotations

from kayfabe.domain.services.wrestler_wiki_summary_text import (
    MAX_CHARS,
    normalize_profile_summary,
)


def test_strips_markdown_and_joins_lines() -> None:
    out = normalize_profile_summary(
        "**요약**\n- Roman Reigns는 미국의 선수다.\n- WWE 소속이다."
    )
    assert out == "요약 Roman Reigns는 미국의 선수다. WWE 소속이다."


def test_no_hangul_is_none() -> None:
    assert normalize_profile_summary("Roman Reigns is a wrestler.") is None
    assert normalize_profile_summary("") is None


def test_long_output_cut_at_sentence_end() -> None:
    out = normalize_profile_summary("가나다. " * 200)
    assert out is not None
    assert len(out) <= MAX_CHARS
    assert out.endswith(".")
