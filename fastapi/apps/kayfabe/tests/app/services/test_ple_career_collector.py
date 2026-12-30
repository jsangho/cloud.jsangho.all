"""역대 PLE 결과 수집기 — 위키 포트는 가짜다."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from kayfabe.app.services.ple_career_collector import NOT_WWE, PleCareerCollector
from kayfabe.domain.services.ple_career_results import PleEventRef
from ontology.app.ports.output.wiki_article_port import (
    WikiArticlePort,
    WikiSection,
    WikiSectionText,
)
from ontology.app.ports.output.wiki_title_port import WikiTitle, WikiTitlePort


def _table(line: str) -> str:
    return "{{Pro wrestling results table\n| match1 = " + line + "\n}}"


class FakeArticles(WikiArticlePort):
    def __init__(self, sections: list[WikiSection], texts: dict[str, str]) -> None:
        self._sections = tuple(sections)
        self._texts = texts
        self.read: list[str] = []

    async def sections(self, title: str) -> tuple[WikiSection, ...] | None:
        return self._sections

    async def read_section(self, title: str, index: str) -> WikiSectionText | None:
        self.read.append(index)
        raw = self._texts.get(index)
        if raw is None:
            return None
        return WikiSectionText(
            title=title, index=index, line="", text=raw, revision_id="7", raw_text=raw
        )


class FakeTitles(WikiTitlePort):
    async def resolve(self, titles: Sequence[str]) -> dict[str, WikiTitle] | None:
        renamed = {'Seth "Freakin" Rollins': "Seth Rollins"}
        return {t: WikiTitle(requested=t, canonical=renamed.get(t, t)) for t in titles}


@pytest.mark.asyncio
async def test_episode_redirected_into_a_big_article_reads_only_its_own_section() -> (
    None
):
    """SNME 회차는 큰 문서의 같은 이름 절로 간다 — `Results` 전체를 읽으면 회차가 섞인다."""
    articles = FakeArticles(
        [
            WikiSection(index="6", line="Results", level=2),
            WikiSection(index="52", line="Saturday Night's Main Event XLII", level=4),
            WikiSection(index="53", line="Saturday Night's Main Event XLIII", level=4),
        ],
        {
            "6": _table("[[A]] defeated [[B]]")
            + _table("[[AJ Styles]] defeated [[C]]"),
            "52": _table("[[A]] defeated [[B]]"),
            "53": _table("[[AJ Styles]] defeated [[Shinsuke Nakamura]]"),
        },
    )
    collector = PleCareerCollector(articles=articles, titles=FakeTitles())
    result = await collector.collect(
        PleEventRef(title="Saturday Night's Main Event XLIII", year=2026)
    )
    assert not isinstance(result, str)
    assert articles.read == ["0", "53"]
    assert [(r.article_title, r.outcome) for r in result.rows] == [
        ("AJ Styles", "win"),
        ("Shinsuke Nakamura", "loss"),
    ]


@pytest.mark.asyncio
async def test_link_targets_are_resolved_to_canonical_titles() -> None:
    articles = FakeArticles(
        [WikiSection(index="5", line="Results", level=2)],
        {"5": _table('[[Drew McIntyre]] defeated [[Seth "Freakin" Rollins]] (c)')},
    )
    result = await PleCareerCollector(articles=articles, titles=FakeTitles()).collect(
        PleEventRef(title="WrestleMania XL", year=2024)
    )
    assert not isinstance(result, str)
    assert result.revision_id == 7
    assert [r.article_title for r in result.rows] == ["Drew McIntyre", "Seth Rollins"]


@pytest.mark.asyncio
async def test_event_promoted_by_another_promotion_is_not_counted() -> None:
    """WWE가 제작만 맡은 AAA 대회(2026-12-30 사용자 — WWE 관련 기록만)."""
    articles = FakeArticles(
        [WikiSection(index="5", line="Results", level=2)],
        {
            "0": "{{Infobox wrestling event\n|promotion = [[Lucha Libre AAA Worldwide]]<br>[[WWE]]\n}}",
            "5": _table("[[A]] defeated [[B]]"),
        },
    )
    result = await PleCareerCollector(articles=articles, titles=FakeTitles()).collect(
        PleEventRef(title="Triplemanía XXXIII", year=2025)
    )
    assert result == NOT_WWE
    assert articles.read == ["0"]
