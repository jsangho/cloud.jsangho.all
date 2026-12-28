"""벨트별 **역대 재위** — 위키 타이틀 이력 문서에서 읽는다. 모델을 부르지 않는다.

## 문서 이름은 사람이 적은 표에서 온다

`List of current champions in WWE`의 벨트 링크를 따라가면 될 것 같지만, 위키 포트가
주는 본문은 `reduce_markup`을 거쳐 **링크가 풀려 있다.** 그래서 대회 문서 표
(`wiki_event_titles`)처럼 사람이 적는다. 20개 전부 2026-12-28에 재위 템플릿 수를
세어 확인했다(WWE 챔피언 166행 · IC 205행 · US 213행 …).

## 같은 이름의 옛 벨트를 집지 않게 — 보드와 대조한다

`List of WWE Women's Champions`처럼 이름이 같은 **폐지된 계보**가 따로 있는 벨트가
있다. 그래서 적재 전에 이력의 마지막 행이 지금 보드의 재위와 같은지
(`agrees_with_board` — 날짜와 이름 둘 다) 본다. 안 맞으면 그 벨트는 쓰지 않는다.

## 읽는 절

`Reigns`가 있으면 그것, 없으면 `Title history`. 20개 문서 전부 둘 중 하나였다.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from kayfabe.domain.services.title_reign_parser import WikiReign, parse_title_reigns
from ontology.app.ports.output.wiki_article_port import WikiArticlePort

logger = logging.getLogger(__name__)

#: 보드 벨트 이름 → 역대 재위 표가 있는 위키 문서.
BELT_HISTORY_ARTICLES: dict[str, str] = {
    "Undisputed WWE Championship": "List of WWE Champions",
    "World Heavyweight Championship": "World Heavyweight Championship (WWE)",
    "WWE Women's Championship": "List of WWE Women's Champions",
    "Women's World Championship": "List of Women's World Champions (WWE)",
    "WWE Intercontinental Championship": "List of WWE Intercontinental Champions",
    "WWE United States Championship": "List of WWE United States Champions",
    "Women's Intercontinental Championship": "WWE Women's Intercontinental Championship",
    "Women's United States Championship": "WWE Women's United States Championship",
    "World Tag Team Championship": "List of World Tag Team Champions (WWE)",
    "WWE Tag Team Championship": "List of WWE Tag Team Champions",
    "WWE Women's Tag Team Championship": "List of WWE Women's Tag Team Champions",
    "NXT Championship": "List of NXT Champions",
    "NXT Women's Championship": "List of NXT Women's Champions",
    "NXT North American Championship": "List of NXT North American Champions",
    "NXT Women's North American Championship": "NXT Women's North American Championship",
    "NXT Tag Team Championship": "List of NXT Tag Team Champions",
    "WWE Evolve Championship": "WWE Evolve Men's Championship",
    "WWE Evolve Women's Championship": "WWE Evolve Women's Championship",
    "WWE ID Championship": "WWE ID Championship",
    "WWE ID Women's Championship": "WWE Women's ID Championship",
}

_SECTION_PREFERENCE = ("reigns", "title history")


@dataclass(frozen=True)
class TitleHistory:
    belt_name: str
    #: 위키가 말하는 정규 문서 제목과 판본 — 계보이자 재현의 열쇠다.
    source_title: str
    source_revision: str | None
    reigns: tuple[WikiReign, ...]


class WikiTitleHistoryLookup:
    def __init__(self, articles: WikiArticlePort) -> None:
        self._articles = articles

    async def find(self, belt_name: str) -> TitleHistory | None:
        """모르는 벨트·절 없음·행 없음은 `None` — "모른다"를 빈 이력으로 바꾸지 않는다."""
        title = BELT_HISTORY_ARTICLES.get(belt_name)
        if title is None:
            return None
        sections = await self._articles.sections(title)
        if not sections:
            return None
        by_name = {s.line.strip().casefold(): s.index for s in sections}
        index = next((by_name[n] for n in _SECTION_PREFERENCE if n in by_name), None)
        if index is None:
            logger.info("[kayfabe.title_history] 이력 절 없음 | title=%s", title)
            return None
        section = await self._articles.read_section(title, index)
        if section is None:
            return None
        reigns = parse_title_reigns(section.text)
        if not reigns:
            return None
        return TitleHistory(
            belt_name=belt_name,
            source_title=section.title,
            source_revision=section.revision_id,
            reigns=reigns,
        )
