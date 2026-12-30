"""선수 이름 → 위키 문서 고르기. `(wrestler)` 우선 · 모호하면 고르지 않는다."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from kayfabe.app.services.wrestler_wiki_titles import choose_titles
from ontology.app.ports.output.wiki_title_port import WikiTitle, WikiTitlePort

PAGES = {
    "Kyoki (wrestler)": WikiTitle("Kyoki (wrestler)", "Hiromu Takahashi"),
    "Kyoki": WikiTitle("Kyoki", "Kyoki (album)"),
    "IYO SKY": WikiTitle("IYO SKY", "Iyo Sky"),
    "Penta": WikiTitle("Penta", "Penta", is_disambiguation=True),
    "Angel": WikiTitle("Angel", "Angel"),  # 천사 문서 — 동음이의가 아니다
    "Angel Garza": WikiTitle("Angel Garza", "Angel Garza"),
    "A": WikiTitle("A", "Same Page"),
    "B": WikiTitle("B", "Same Page"),
}


class _Titles(WikiTitlePort):
    def __init__(self, *, fail: bool = False) -> None:
        self._fail = fail

    async def resolve(self, titles: Sequence[str]) -> dict[str, WikiTitle] | None:
        if self._fail:
            return None
        return {t: PAGES.get(t, WikiTitle(t, None)) for t in titles}


@pytest.mark.asyncio
async def test_suffix_wins_then_plain_name() -> None:
    choice = await choose_titles(["Kyoki", "IYO SKY"], _Titles())
    assert choice is not None
    assert choice.chosen == {"Kyoki": "Hiromu Takahashi", "IYO SKY": "Iyo Sky"}


@pytest.mark.asyncio
async def test_ambiguous_missing_and_shared_are_skipped() -> None:
    choice = await choose_titles(["Penta", "Nobody", "A", "B"], _Titles())
    assert choice is not None
    assert choice.chosen == {}
    assert choice.skipped["Penta"] == "동음이의 문서"
    assert choice.skipped["Nobody"] == "문서 없음"
    assert "Same Page" in choice.skipped["A"]
    assert "Same Page" in choice.skipped["B"]


@pytest.mark.asyncio
async def test_resolver_failure_is_none() -> None:
    assert await choose_titles(["IYO SKY"], _Titles(fail=True)) is None


@pytest.mark.asyncio
async def test_pinned_name_uses_only_the_pinned_article() -> None:
    choice = await choose_titles(["Angel"], _Titles())
    assert choice is not None
    assert choice.chosen == {"Angel": "Angel Garza"}


@pytest.mark.asyncio
async def test_team_members_pinned_to_their_own_articles() -> None:
    """`(wrestler)` 가 팀 문서로 넘어가도 고정표가 개인 문서를 고른다."""
    pages = {
        **PAGES,
        "Montez Ford": WikiTitle("Montez Ford", "Montez Ford"),
        "Angelo Dawkins": WikiTitle("Angelo Dawkins", "Angelo Dawkins"),
    }

    class _Team(WikiTitlePort):
        async def resolve(self, titles: Sequence[str]) -> dict[str, WikiTitle] | None:
            return {t: pages.get(t, WikiTitle(t, "Street Profits")) for t in titles}

    choice = await choose_titles(["Montez Ford", "Angelo Dawkins"], _Team())
    assert choice is not None
    assert choice.chosen == {
        "Montez Ford": "Montez Ford",
        "Angelo Dawkins": "Angelo Dawkins",
    }
