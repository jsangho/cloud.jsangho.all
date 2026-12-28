"""벨트 → 이력 문서 → 재위. 절 고르기 규칙과 모르는 벨트 처리."""

from __future__ import annotations

import pytest

from kayfabe.app.services.wiki_title_history import (
    BELT_HISTORY_ARTICLES,
    WikiTitleHistoryLookup,
)
from ontology.app.ports.output.wiki_article_port import (
    WikiArticlePort,
    WikiSection,
    WikiSectionText,
)

ROW = "{{PWtitlereign\n|number = 1\n|champion = {{sortname|Max|Abrams}}\n|date = {{dts|June 26, 2026}}\n|days = {{age in days|June 26, 2026}}\n}}"


class _Articles(WikiArticlePort):
    def __init__(self, lines: tuple[str, ...]) -> None:
        self._lines = lines
        self.read: list[str] = []

    async def sections(self, title: str) -> tuple[WikiSection, ...] | None:
        return tuple(
            WikiSection(index=str(i + 1), line=line, level=2)
            for i, line in enumerate(self._lines)
        )

    async def read_section(self, title: str, index: str) -> WikiSectionText | None:
        self.read.append(index)
        return WikiSectionText(
            title=title, index=index, line="", text=ROW, revision_id="123"
        )


def test_all_twenty_board_belts_have_an_article() -> None:
    assert len(BELT_HISTORY_ARTICLES) == 20


@pytest.mark.asyncio
async def test_prefers_reigns_section() -> None:
    articles = _Articles(("History", "Title history", "Reigns"))
    history = await WikiTitleHistoryLookup(articles).find("WWE ID Championship")
    assert articles.read == ["3"]
    assert history is not None
    assert history.reigns[0].champion == "Max Abrams"
    assert history.source_revision == "123"


@pytest.mark.asyncio
async def test_falls_back_to_title_history() -> None:
    articles = _Articles(("Title history", "Combined reigns"))
    assert await WikiTitleHistoryLookup(articles).find("NXT Championship") is not None
    assert articles.read == ["1"]


@pytest.mark.asyncio
async def test_unknown_belt_or_no_section_is_none() -> None:
    assert (
        await WikiTitleHistoryLookup(_Articles(("Reigns",))).find("Speed Championship")
        is None
    )
    assert (
        await WikiTitleHistoryLookup(_Articles(("History",))).find("NXT Championship")
        is None
    )
