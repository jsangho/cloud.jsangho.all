"""선수 위키 프로필 수집 — 가짜 위키 포트·가짜 요약기. 네트워크 없음."""

from __future__ import annotations

from pathlib import Path

import pytest

from kayfabe.app.ports.output.wrestler_wiki_summarizer import WrestlerWikiSummarizer
from kayfabe.app.services.wrestler_wiki_profile_collector import (
    WrestlerWikiProfileCollector,
)
from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile
from kayfabe.domain.services.wrestler_wiki_profile_parser import (
    lead_hash,
    lead_plain_text,
)
from ontology.app.ports.output.wiki_article_port import (
    WikiArticlePort,
    WikiSection,
    WikiSectionText,
    reduce_markup,
)

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "wiki_profiles"
PENTA = reduce_markup((FIXTURES / "pentagon_jr.wikitext").read_text(encoding="utf-8"))


class _Articles(WikiArticlePort):
    def __init__(self, text: str | None, revision: str | None = "1393794346") -> None:
        self.text = text
        self.revision = revision
        self.calls: list[tuple[str, str]] = []

    async def sections(self, title: str) -> tuple[WikiSection, ...] | None:
        return ()

    async def read_section(self, title: str, index: str) -> WikiSectionText | None:
        self.calls.append((title, index))
        if self.text is None:
            return None
        return WikiSectionText(
            title="Pentagón Jr.",
            index=index,
            line="",
            text=self.text,
            revision_id=self.revision,
        )


class _Summarizer(WrestlerWikiSummarizer):
    def __init__(self, reply: str | None = "펜타는 멕시코 선수다.") -> None:
        self.reply = reply
        self.calls = 0

    @property
    def model_name(self) -> str:
        return "m-1"

    async def summarize(self, wrestler_name: str, lead_text: str) -> str | None:
        self.calls += 1
        return self.reply


def _previous(lead: str, summary: str | None) -> WrestlerWikiProfile:
    return WrestlerWikiProfile(
        wrestler_name="Penta",
        article_title="Pentagón Jr.",
        article_url="u",
        revision_id=1,
        ring_names=(),
        debut=None,
        retired=None,
        lead_text=lead,
        lead_hash=lead_hash(lead),
        summary_ko=summary,
        summary_model="old-model" if summary else None,
    )


@pytest.mark.asyncio
async def test_new_profile_with_summary() -> None:
    articles, summarizer = _Articles(PENTA), _Summarizer()
    outcome = await WrestlerWikiProfileCollector(
        articles=articles, summarizer=summarizer
    ).collect("Penta", "Pentagón Jr.", previous=None)

    assert articles.calls == [("Pentagón Jr.", "0")]
    profile = outcome.profile
    assert profile is not None
    assert profile.article_title == "Pentagón Jr."
    assert profile.article_url == "https://en.wikipedia.org/wiki/Pentag%C3%B3n_Jr."
    assert profile.revision_id == 1393794346
    assert profile.debut == "2007"
    assert "Penta" in profile.ring_names
    assert profile.summary_ko == "펜타는 멕시코 선수다."
    assert profile.summary_model == "m-1"
    assert outcome.summary_status == "new"
    assert outcome.has_infobox


@pytest.mark.asyncio
async def test_unchanged_lead_keeps_summary_without_calling_model() -> None:
    summarizer = _Summarizer()
    previous = _previous(lead_plain_text(PENTA), "예전 요약")
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA), summarizer=summarizer
    ).collect("Penta", "Pentagón Jr.", previous=previous)

    assert summarizer.calls == 0
    assert outcome.summary_status == "kept"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko == "예전 요약"
    assert outcome.profile.summary_model == "old-model"


@pytest.mark.asyncio
async def test_unchanged_lead_kept_even_with_no_summary() -> None:
    previous = _previous(lead_plain_text(PENTA), "예전 요약")
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA), summarizer=None
    ).collect("Penta", "Pentagón Jr.", previous=previous)
    assert outcome.summary_status == "kept"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko == "예전 요약"


@pytest.mark.asyncio
async def test_changed_lead_without_summarizer_drops_old_summary() -> None:
    previous = _previous("옛 첫머리", "예전 요약")
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA), summarizer=None
    ).collect("Penta", "Pentagón Jr.", previous=previous)
    assert outcome.summary_status == "dropped"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko is None
    assert outcome.profile.summary_model is None


@pytest.mark.asyncio
async def test_changed_lead_regenerates() -> None:
    summarizer = _Summarizer()
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA), summarizer=summarizer
    ).collect("Penta", "Pentagón Jr.", previous=_previous("옛 첫머리", "예전 요약"))
    assert summarizer.calls == 1
    assert outcome.summary_status == "new"


@pytest.mark.asyncio
async def test_model_failure_writes_profile_without_summary() -> None:
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA), summarizer=_Summarizer(reply=None)
    ).collect("Penta", "Pentagón Jr.", previous=None)
    assert outcome.summary_status == "failed"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko is None


@pytest.mark.asyncio
async def test_fetch_failure_is_reported() -> None:
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(None), summarizer=None
    ).collect("Penta", "Pentagón Jr.", previous=None)
    assert outcome.profile is None
    assert outcome.problem == "문서 조회 실패"


@pytest.mark.asyncio
async def test_no_infobox_is_not_saved_and_summarizer_is_not_called() -> None:
    """팀·스테이블 문서(선수 정보 상자 없음)의 첫머리를 선수 소개로 내지 않는다."""
    summarizer = _Summarizer()
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles("Pretty Deadly is a tag team."), summarizer=summarizer
    ).collect("Elton Prince", "Pretty Deadly", previous=None)
    assert outcome.profile is None
    assert outcome.problem == "선수 정보 상자 없음"
    assert summarizer.calls == 0


@pytest.mark.asyncio
async def test_missing_revision_is_none() -> None:
    outcome = await WrestlerWikiProfileCollector(
        articles=_Articles(PENTA, revision=None), summarizer=None
    ).collect("Penta", "Pentagón Jr.", previous=None)
    assert outcome.profile is not None
    assert outcome.profile.revision_id is None
