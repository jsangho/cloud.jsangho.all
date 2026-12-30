"""역대 PLE 결과 수집 — 위키 목록 → 대회 문서 결과표 → 선수 문서 정규 제목.

규칙(무엇을 세는가)은 `domain/services/ple_career_results`에 있고, 여기는 위키에 묻는
순서만 안다. 모델을 부르지 않는다.

**링크 대상은 리다이렉트를 따라 정규 제목으로 바꾼다.** 결과표는 그 시절 표기로 링크를
걸어서(`[[Seth "Freakin" Rollins]]`) 같은 사람이 문서마다 다른 이름으로 적힌다.
선수 프로필(`wrestler_wiki_profiles.article_title`)은 정규 제목이므로 그쪽에 맞춘다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from kayfabe.app.ports.output.ple_career_result_repository import CareerResultRow
from kayfabe.domain.services.ple_career_results import (
    CareerMatch,
    PleEventRef,
    is_wwe_promoted,
    parse_ple_event_list,
    parse_results_tables,
    parse_snme_episode_list,
)
from ontology.app.ports.output.wiki_article_port import WikiArticlePort
from ontology.app.ports.output.wiki_title_port import WikiTitlePort

EVENT_LIST_TITLE = "List of WWE pay-per-view and livestreaming supercards"
#: SNME 회차 표가 있는 문서. PLE 목록에 없는 옛 회차(1985~2008)를 여기서 줍는다.
SNME_TITLE = "Saturday Night's Main Event"

#: `collect`가 돌려주는 이유 중 하나 — 이 대회는 **세지 않아야 한다**(이미 저장된 행도
#: 지운다). 다른 이유는 "못 읽었다"라서 저장된 행을 건드리지 않는다.
NOT_WWE = "WWE 주최 아님"

#: 결과표가 들어 있을 법한 절 이름. 앞의 것부터 읽는다.
_SECTION_HINTS = (re.compile(r"result", re.I), re.compile(r"event|match", re.I))


@dataclass(frozen=True)
class EventResults:
    event: PleEventRef
    revision_id: int | None
    matches: list[CareerMatch]
    rows: list[CareerResultRow]


class PleCareerCollector:
    def __init__(self, *, articles: WikiArticlePort, titles: WikiTitlePort) -> None:
        self._articles = articles
        self._titles = titles

    async def list_events(self) -> list[PleEventRef] | None:
        """목록 문서의 지난 대회들. 읽지 못하면 `None`."""
        sections = await self._articles.sections(EVENT_LIST_TITLE)
        if not sections:
            return None
        past = next((s for s in sections if s.line.strip() == "Past events"), None)
        if past is None:
            return None
        section = await self._articles.read_section(EVENT_LIST_TITLE, past.index)
        if section is None or section.raw_text is None:
            return None
        events = parse_ple_event_list(section.raw_text)
        # SNME 옛 회차를 덧붙인다 — 읽지 못하면 PLE 목록만으로 간다(있던 동작 그대로).
        known = {e.title for e in events}
        events += [e for e in await self._snme_episodes() if e.title not in known]
        return events

    async def _snme_episodes(self) -> list[PleEventRef]:
        sections = await self._articles.sections(SNME_TITLE)
        table = next((s for s in sections or () if s.line.strip() == "Events"), None)
        if table is None:
            return []
        text = await self._articles.read_section(SNME_TITLE, table.index)
        if text is None or text.raw_text is None:
            return []
        return parse_snme_episode_list(text.raw_text)

    async def collect(self, event: PleEventRef) -> EventResults | str:
        """대회 하나. 실패하면 **이유 문자열**을 돌려준다 — 부르는 쪽이 보고만 한다."""
        sections = await self._articles.sections(event.title)
        if sections is None:
            return "문서 조회 실패"
        # 주최 단체를 먼저 본다(`is_wwe_promoted`) — AAA 대회는 결과표를 읽지 않는다.
        lead = await self._articles.read_section(event.title, "0")
        if lead is not None and lead.raw_text and not is_wwe_promoted(lead.raw_text):
            return NOT_WWE
        matches: list[CareerMatch] = []
        revision: str | None = None
        # **회차가 큰 문서의 한 절로 넘어가는 대회가 있다** — `Saturday Night's Main
        # Event XLIII`는 `Saturday Night's Main Event` 문서의 같은 이름 절로 간다(2026-12-30
        # 실측). 그 문서의 `Results`를 읽으면 모든 회차가 한 대회로 잡힌다. 제목과 같은
        # 이름의 절이 있으면 그 절(하위 절 포함)만 읽는다.
        own = [s for s in sections if s.line.strip() == event.title]
        for hint in _SECTION_HINTS if not own else (None,):
            candidates = (
                own if hint is None else [s for s in sections if hint.search(s.line)]
            )
            for section in candidates:
                text = await self._articles.read_section(event.title, section.index)
                if text is None or text.raw_text is None:
                    continue
                matches = parse_results_tables(text.raw_text)
                if matches:
                    revision = text.revision_id
                    break
            if matches:
                break
        if not matches:
            return "결과표 없음"

        names = sorted({p for m in matches for p in m.people})
        resolved = await self._titles.resolve(names)
        if resolved is None:
            return "선수 문서 이름 조회 실패"
        canonical = {
            name: (hit.canonical if hit is not None and hit.canonical else name)
            for name in names
            for hit in [resolved.get(name)]
        }
        return EventResults(
            event=event,
            revision_id=int(revision) if revision and revision.isdigit() else None,
            matches=matches,
            rows=to_rows(matches, canonical),
        )


def to_rows(
    matches: list[CareerMatch], canonical: dict[str, str]
) -> list[CareerResultRow]:
    """경기 → 선수 한 명당 한 행. 한 경기에 같은 사람이 두 번 잡히면 처음 것만 둔다."""
    rows: list[CareerResultRow] = []
    for match in matches:
        seen: set[str] = set()
        for outcome, people in (
            ("win", match.winners),
            ("loss", match.losers),
            ("draw", match.drawn),
        ):
            for person in people:
                title = canonical.get(person, person)
                if title in seen:
                    continue
                seen.add(title)
                rows.append(
                    CareerResultRow(
                        match_key=match.key, article_title=title, outcome=outcome
                    )
                )
    return rows
