"""선수 한 명의 위키 프로필을 모은다 — 0번 절 하나를 읽고, 필요할 때만 요약을 만든다.

문서 제목은 부르는 쪽이 `wrestler_wiki_titles.choose_titles`로 이미 골라 온다 —
조회수 수집과 같은 문서를 본다.

## 요약을 다시 만드는 때

첫머리 글의 지문(`lead_hash`)이 저장된 것과 같고 요약이 이미 있으면 **그대로 둔다**
(모델을 부르지 않는다). 지문이 바뀌었는데 요약기가 없으면(`--no-summary`) 요약을
**비운다** — 옛 원문으로 만든 요약을 새 원문 옆에 두지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass

from kayfabe.app.ports.output.wrestler_wiki_summarizer import WrestlerWikiSummarizer
from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile
from kayfabe.domain.services.wrestler_wiki_profile_parser import (
    article_url,
    lead_hash,
    lead_plain_text,
    parse_wrestler_infobox,
)
from ontology.app.ports.output.wiki_article_port import WikiArticlePort

#: 0번 절 — 정보 상자와 첫머리 문단이 있는 곳.
LEAD_SECTION = "0"


@dataclass(frozen=True)
class ProfileOutcome:
    name: str
    #: 못 읽었으면 `None`이고 이유가 `problem`에 있다.
    profile: WrestlerWikiProfile | None
    #: `new` 새로 만듦 · `kept` 원문 그대로라 유지 · `failed` 모델 실패 ·
    #: `off` 요약기 없음 · `dropped` 원문이 바뀌었는데 요약기가 없어 비움.
    summary_status: str = "off"
    has_infobox: bool = False
    problem: str | None = None


class WrestlerWikiProfileCollector:
    def __init__(
        self,
        *,
        articles: WikiArticlePort,
        summarizer: WrestlerWikiSummarizer | None,
    ) -> None:
        self._articles = articles
        self._summarizer = summarizer

    async def collect(
        self, name: str, title: str, *, previous: WrestlerWikiProfile | None
    ) -> ProfileOutcome:
        section = await self._articles.read_section(title, LEAD_SECTION)
        if section is None:
            return ProfileOutcome(name=name, profile=None, problem="문서 조회 실패")
        lead = lead_plain_text(section.text)
        if not lead:
            return ProfileOutcome(name=name, profile=None, problem="첫머리 글 없음")

        facts = parse_wrestler_infobox(section.text)
        if facts is None:
            # 선수 정보 상자가 없으면 팀·스테이블 문서다(Elton Prince → Pretty Deadly ·
            # Osiris Griffin → DarkState, 2026-12-29 실측). 그 첫머리를 선수 소개로 내면
            # 틀린 말이 되므로 저장하지 않는다 — 요약 모델도 부르지 않는다.
            return ProfileOutcome(
                name=name, profile=None, problem="선수 정보 상자 없음"
            )
        fingerprint = lead_hash(lead)
        summary, model, status = await self._summary(name, lead, fingerprint, previous)
        revision = section.revision_id
        profile = WrestlerWikiProfile(
            wrestler_name=name,
            article_title=section.title,
            article_url=article_url(section.title),
            revision_id=int(revision) if revision and revision.isdigit() else None,
            ring_names=facts.ring_names,
            debut=facts.debut,
            retired=facts.retired,
            lead_text=lead,
            lead_hash=fingerprint,
            summary_ko=summary,
            summary_model=model,
        )
        return ProfileOutcome(
            name=name,
            profile=profile,
            summary_status=status,
            has_infobox=True,
        )

    async def _summary(
        self,
        name: str,
        lead: str,
        fingerprint: str,
        previous: WrestlerWikiProfile | None,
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
        summary = await self._summarizer.summarize(name, lead)
        if summary is None:
            return None, None, "failed"
        return summary, self._summarizer.model_name, "new"
