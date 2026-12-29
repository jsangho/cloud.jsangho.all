"""대회 하나의 위키 첫머리를 모은다 — 0번 절 하나를 읽고, 필요할 때만 요약을 만든다.

문서 제목은 부르는 쪽이 `wiki_event_titles.article_title_for`로 이미 골라 온다 —
결과 확정·관중 수집과 같은 문서를 본다. 첫머리 평문·지문·주소는 선수판 파서
(`wrestler_wiki_profile_parser`)의 함수를 그대로 쓴다 — 정보 상자를 걷어 내고 문단만
남기는 규칙은 문서 종류와 상관없다.

## 요약을 다시 만드는 때

선수판(`wrestler_wiki_profile_collector`)과 같다. 첫머리 글의 지문(`lead_hash`)이
저장된 것과 같고 요약이 이미 있으면 **그대로 둔다**(모델을 부르지 않는다). 지문이
바뀌었는데 요약기가 없으면(`--no-summary`) 요약을 **비운다**.
"""

from __future__ import annotations

from dataclasses import dataclass

from kayfabe.app.ports.output.event_wiki_summarizer import EventWikiSummarizer
from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile
from kayfabe.domain.services.wrestler_wiki_profile_parser import (
    article_url,
    lead_hash,
    lead_plain_text,
)
from ontology.app.ports.output.wiki_article_port import WikiArticlePort

#: 0번 절 — 정보 상자와 첫머리 문단이 있는 곳.
LEAD_SECTION = "0"


@dataclass(frozen=True)
class EventProfileOutcome:
    slug: str
    #: 못 읽었으면 `None`이고 이유가 `problem`에 있다.
    profile: EventWikiProfile | None
    #: `new` 새로 만듦 · `kept` 원문 그대로라 유지 · `failed` 모델 실패 ·
    #: `off` 요약기 없음 · `dropped` 원문이 바뀌었는데 요약기가 없어 비움.
    summary_status: str = "off"
    problem: str | None = None


class EventWikiProfileCollector:
    def __init__(
        self,
        *,
        articles: WikiArticlePort,
        summarizer: EventWikiSummarizer | None,
    ) -> None:
        self._articles = articles
        self._summarizer = summarizer

    async def collect(
        self, slug: str, title: str, *, previous: EventWikiProfile | None
    ) -> EventProfileOutcome:
        section = await self._articles.read_section(title, LEAD_SECTION)
        if section is None:
            return EventProfileOutcome(
                slug=slug, profile=None, problem="문서 조회 실패"
            )
        lead = lead_plain_text(section.text)
        if not lead:
            return EventProfileOutcome(
                slug=slug, profile=None, problem="첫머리 글 없음"
            )

        fingerprint = lead_hash(lead)
        summary, model, status = await self._summary(
            section.title, lead, fingerprint, previous
        )
        revision = section.revision_id
        profile = EventWikiProfile(
            event_slug=slug,
            article_title=section.title,
            article_url=article_url(section.title),
            revision_id=int(revision) if revision and revision.isdigit() else None,
            lead_text=lead,
            lead_hash=fingerprint,
            summary_ko=summary,
            summary_model=model,
        )
        return EventProfileOutcome(slug=slug, profile=profile, summary_status=status)

    async def _summary(
        self,
        title: str,
        lead: str,
        fingerprint: str,
        previous: EventWikiProfile | None,
    ) -> tuple[str | None, str | None, str]:
        if (
            previous is not None
            and previous.lead_hash == fingerprint
            and previous.summary_ko
        ):
            return previous.summary_ko, previous.summary_model, "kept"
        if self._summarizer is None:
            dropped = previous is not None and bool(previous.summary_ko)
            return None, None, "dropped" if dropped else "off"
        summary = await self._summarizer.summarize(title, lead)
        if summary is None:
            return None, None, "failed"
        return summary, self._summarizer.model_name, "new"
