"""위키 대회 문서에서 **경기 시간과 관중 수**를 읽는다 — 모델을 부르지 않는다.

결과 확정(`wiki_result_lookup`)과 같은 문서·같은 짝짓기(`pair_results`)를 쓴다.
승자를 맞춘 그 줄에 `timeN`이 붙어 있으므로, 짝짓기가 검증된 만큼 시간도 맞는 경기에
붙는다. 새 규칙을 만들지 않은 이유다.

## 넣지 않은 것 — 평점

`Reception` 절에 Wrestling Observer 별점이 있지만, 경기를 "the six-man tag team
match"처럼 **묘사로만** 가리킨다. 순서로 맞추면 프리쇼·다크 매치가 섞일 때 조용히
틀린다. 확실히 짝지을 수 없는 값은 넣지 않는다(2026-12-28 결정).

## 빈칸은 빈칸이다

- 승자 없는 경기(무승부·노컨테스트)는 `pair_results`가 건너뛰므로 시간이 비어 남는다.
- 문서 이름을 모르거나 `Results` 절이 없으면 `None`을 돌려준다 — "모른다"를 "0"으로
  바꾸지 않는다.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from kayfabe.app.services.wiki_event_titles import article_title_for
from kayfabe.domain.services.event_infobox_parser import parse_attendance
from kayfabe.domain.services.ple_card_parser import parse_results_tables
from kayfabe.domain.services.wiki_result_pairing import MatchCandidate, pair_results
from ontology.app.ports.output.wiki_article_port import WikiArticlePort

logger = logging.getLogger(__name__)

_RESULTS_SECTION = "results"
_LEAD_SECTION = "0"


@dataclass(frozen=True)
class EventFacts:
    """대회 하나에서 읽은 것. 읽지 못한 칸은 비어 있다."""

    attendance: int | None
    #: `match_key` → 초.
    durations: dict[str, int] = field(default_factory=dict)
    #: 짝을 못 지은 경기 수 — 사람이 보고를 읽을 때 쓴다.
    unpaired: int = 0


class WikiEventFactsLookup:
    def __init__(self, articles: WikiArticlePort) -> None:
        self._articles = articles

    async def find(
        self, event_slug: str, candidates: Sequence[MatchCandidate]
    ) -> EventFacts | None:
        title = article_title_for(event_slug)
        if title is None:
            return None
        sections = await self._articles.sections(title)
        if not sections:
            return None

        lead = await self._articles.read_section(title, _LEAD_SECTION)
        attendance = parse_attendance(lead.text) if lead is not None else None

        index = next(
            (
                s.index
                for s in sections
                if s.line.strip().casefold() == _RESULTS_SECTION
            ),
            None,
        )
        if index is None or not candidates:
            return EventFacts(attendance=attendance, unpaired=len(candidates))
        section = await self._articles.read_section(title, index)
        if section is None:
            return EventFacts(attendance=attendance, unpaired=len(candidates))

        paired, unpaired = pair_results(candidates, parse_results_tables(section.text))
        durations = {
            result.candidate.key: result.row.duration_seconds
            for result in paired
            if result.row.duration_seconds is not None
        }
        logger.info(
            "[kayfabe.wiki_facts] %s | 관중 %s · 시간 %d/%d",
            event_slug,
            attendance,
            len(durations),
            len(candidates),
        )
        return EventFacts(
            attendance=attendance, durations=durations, unpaired=len(unpaired)
        )


def changes_for(
    current_attendance: int | None,
    current_durations: dict[str, int] | Mapping[str, int],
    facts: EventFacts,
) -> tuple[int | None, dict[str, int]]:
    """새로 쓰거나 바뀐 값만. **위키가 비운 칸으로 기존 값을 지우지 않는다.**

    돌려주는 관중 수가 `None`이면 쓸 것이 없다는 뜻이다. 여러 번 돌려도 같은 결과
    (멱등)여야 백필을 안심하고 다시 돌릴 수 있다.
    """
    attendance = (
        facts.attendance
        if facts.attendance is not None and facts.attendance != current_attendance
        else None
    )
    durations = {
        key: seconds
        for key, seconds in facts.durations.items()
        if current_durations.get(key) != seconds
    }
    return attendance, durations
