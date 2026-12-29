"""대회 위키 첫머리 수집 — 가짜 위키 포트·가짜 요약기. 네트워크 없음."""

from __future__ import annotations

from pathlib import Path

import pytest

from kayfabe.app.ports.output.event_wiki_summarizer import EventWikiSummarizer
from kayfabe.app.services.event_wiki_profile_collector import (
    EventWikiProfileCollector,
)
from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile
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
SUMMERSLAM = reduce_markup(
    (FIXTURES / "summerslam_2026.wikitext").read_text(encoding="utf-8")
)


class _Articles(WikiArticlePort):
    def __init__(self, text: str | None, revision: str | None = "1392451850") -> None:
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
            title="SummerSlam (2026)",
            index=index,
            line="",
            text=self.text,
            revision_id=self.revision,
        )


class _Summarizer(EventWikiSummarizer):
    def __init__(
        self, reply: str | None = "2026 SummerSlam은 이틀짜리 대회다."
    ) -> None:
        self.reply = reply
        self.calls: list[str] = []

    @property
    def model_name(self) -> str:
        return "m-1"

    async def summarize(self, article_title: str, lead_text: str) -> str | None:
        self.calls.append(article_title)
        return self.reply


def _previous(lead: str, summary: str | None) -> EventWikiProfile:
    return EventWikiProfile(
        event_slug="summerslam",
        article_title="SummerSlam (2026)",
        article_url="u",
        revision_id=1,
        lead_text=lead,
        lead_hash=lead_hash(lead),
        summary_ko=summary,
        summary_model="old-model" if summary else None,
    )


@pytest.mark.asyncio
async def test_new_profile_with_summary() -> None:
    articles, summarizer = _Articles(SUMMERSLAM), _Summarizer()
    outcome = await EventWikiProfileCollector(
        articles=articles, summarizer=summarizer
    ).collect("summerslam", "SummerSlam (2026)", previous=None)

    assert articles.calls == [("SummerSlam (2026)", "0")]
    assert summarizer.calls == ["SummerSlam (2026)"]
    profile = outcome.profile
    assert profile is not None
    assert profile.event_slug == "summerslam"
    assert profile.article_url == "https://en.wikipedia.org/wiki/SummerSlam_(2026)"
    assert profile.revision_id == 1392451850
    # 정보 상자·틀은 걷히고 문단만 남는다.
    assert profile.lead_text.startswith("The 2026 SummerSlam, also promoted as")
    assert "{{" not in profile.lead_text
    assert "attendance" not in profile.lead_text
    assert profile.lead_hash == lead_hash(profile.lead_text)
    assert profile.summary_ko == "2026 SummerSlam은 이틀짜리 대회다."
    assert profile.summary_model == "m-1"
    assert outcome.summary_status == "new"


@pytest.mark.asyncio
async def test_unchanged_lead_keeps_summary_without_calling_model() -> None:
    summarizer = _Summarizer()
    previous = _previous(lead_plain_text(SUMMERSLAM), "예전 요약")
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM), summarizer=summarizer
    ).collect("summerslam", "SummerSlam (2026)", previous=previous)

    assert summarizer.calls == []
    assert outcome.summary_status == "kept"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko == "예전 요약"
    assert outcome.profile.summary_model == "old-model"


@pytest.mark.asyncio
async def test_unchanged_lead_kept_even_with_no_summary() -> None:
    previous = _previous(lead_plain_text(SUMMERSLAM), "예전 요약")
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM), summarizer=None
    ).collect("summerslam", "SummerSlam (2026)", previous=previous)
    assert outcome.summary_status == "kept"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko == "예전 요약"


@pytest.mark.asyncio
async def test_changed_lead_without_summarizer_drops_old_summary() -> None:
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM), summarizer=None
    ).collect(
        "summerslam", "SummerSlam (2026)", previous=_previous("옛 첫머리", "예전 요약")
    )
    assert outcome.summary_status == "dropped"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko is None
    assert outcome.profile.summary_model is None


@pytest.mark.asyncio
async def test_changed_lead_regenerates() -> None:
    summarizer = _Summarizer()
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM), summarizer=summarizer
    ).collect(
        "summerslam", "SummerSlam (2026)", previous=_previous("옛 첫머리", "예전 요약")
    )
    assert len(summarizer.calls) == 1
    assert outcome.summary_status == "new"


@pytest.mark.asyncio
async def test_model_failure_writes_profile_without_summary() -> None:
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM), summarizer=_Summarizer(reply=None)
    ).collect("summerslam", "SummerSlam (2026)", previous=None)
    assert outcome.summary_status == "failed"
    assert outcome.profile is not None
    assert outcome.profile.summary_ko is None


@pytest.mark.asyncio
async def test_fetch_failure_is_reported() -> None:
    outcome = await EventWikiProfileCollector(
        articles=_Articles(None), summarizer=None
    ).collect("summerslam", "SummerSlam (2026)", previous=None)
    assert outcome.profile is None
    assert outcome.problem == "문서 조회 실패"


@pytest.mark.asyncio
async def test_empty_lead_is_reported_and_model_not_called() -> None:
    summarizer = _Summarizer()
    outcome = await EventWikiProfileCollector(
        articles=_Articles("{{Infobox Wrestling event|name=X}}"),
        summarizer=summarizer,
    ).collect("summerslam", "SummerSlam (2026)", previous=None)
    assert outcome.profile is None
    assert outcome.problem == "첫머리 글 없음"
    assert summarizer.calls == []


@pytest.mark.asyncio
async def test_missing_revision_is_none() -> None:
    outcome = await EventWikiProfileCollector(
        articles=_Articles(SUMMERSLAM, revision=None), summarizer=None
    ).collect("summerslam", "SummerSlam (2026)", previous=None)
    assert outcome.profile is not None
    assert outcome.profile.revision_id is None
