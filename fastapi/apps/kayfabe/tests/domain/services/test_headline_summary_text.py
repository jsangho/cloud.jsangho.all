"""요약 문장 다듬기 — 마크다운을 걷고 `- ` 줄로, 한도 안으로."""

from __future__ import annotations

from kayfabe.domain.services.headline_summary_text import (
    MAX_CHARS,
    MAX_LINES,
    normalize_summary,
)


def test_strips_markdown_and_unifies_bullets() -> None:
    raw = (
        "## Raw 요약\n\n"
        "* **946**이 타이틀을 따냈다\n"
        "1. Jacob Fatu가 `복귀`했다\n"
        "• Bayley가 이겼다\n"
    )
    assert normalize_summary(raw) == (
        "- Raw 요약\n- 946이 타이틀을 따냈다\n- Jacob Fatu가 복귀했다\n- Bayley가 이겼다"
    )


def test_caps_lines_and_chars() -> None:
    many = "\n".join(f"- 경기 {i} 결과" for i in range(30))
    out = normalize_summary(many)
    assert out is not None and len(out.splitlines()) == MAX_LINES

    long = "\n".join("- " + "가" * 300 for _ in range(10))
    out = normalize_summary(long)
    assert out is not None and len(out) <= MAX_CHARS


def test_rejects_non_korean_or_too_short() -> None:
    assert normalize_summary("- Penta won\n- Fatu returned") is None
    assert normalize_summary("- 한 줄뿐") is None
    assert normalize_summary("") is None
