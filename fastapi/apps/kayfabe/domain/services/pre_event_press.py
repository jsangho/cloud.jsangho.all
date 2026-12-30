"""대회 전 보도 고르기 — 헤드라인 표에서 예측 근거로 넣을 기사를 뽑는다 (2026-12-30).

## 왜 필요한가

빠진 예측을 채우는 타이머(`fill_missing_predictions.py`)는 매일 돌고 있었다. 그런데도
Survivor Series 두 경기와 Wrestlepalooza 는 예측이 0건이다 — 로그는 매일
`폴백 불가 | 배당 없음` 이었다. 세 에이전트가 **읽을 것이 없어 의견을 못 냈고**,
배당도 없으니 폴백도 못 했다. 타이머가 아니라 **근거가 비어 있던 것**이다.

보도 기사는 **대회 전에 수집해야만** 근거로 쓰인다(계보를 수집 시각으로 잡으므로,
끝난 뒤 넣으면 `unverifiable_corpus` 로 걸리고 그게 맞다). 사람이 대회마다 기억해
돌리던 일을 헤드라인 표(6시간마다 RSS로 쌓인다)에서 자동으로 고르게 한다.

## 고르는 규칙

1. **다가오는 대회만, 날짜가 정해진 것만.** 날짜가 없는 대회는 카드도 비어 있다.
2. **분류가 `news` 인 헤드라인만.** 위클리·PLE 결과 리포트와 다른 단체 글은 뺀다.
3. **예측·의견·목록 글은 뺀다.** 남의 예측을 넣으면 적중률이 남의 칼럼의 적중률이 된다.
4. **대회 참가자나 대회 이름을 언급해야 한다.** 제목, 또는 본문에서 뽑아 둔 명부 이름.
5. **대회 시작 전에 발행된 것만.**
6. **이미 코퍼스에 있는 주소는 다시 받지 않는다.** 하루 상한으로 자른다 — 많이 언급한
   것, 그다음 최신 순.

순수 함수다 — DB·네트워크는 스크립트가 맡는다.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime

from kayfabe.domain.services.riser_reasons import mentions

#: 다가오는 대회를 며칠 앞부터 보는가. 피드는 매체당 며칠치뿐이라, 대회 직전에만
#: 보면 그 전에 나온 기사는 이미 표에서 지나간 뒤다(표는 남지만 앞쪽을 놓친다).
DEFAULT_WINDOW_DAYS = 45

#: 하루에 넣는 기사 수. 기사 하나가 청크 최대 25개를 임베딩한다.
DEFAULT_DAILY_LIMIT = 10

_OPINION = re.compile(
    r"\b(predictions?|picks?|preview|should|grades?|rank(?:ing|ed|s)?|best|worst"
    r"|top \d+|reasons|opinion|fantasy|dream match|power rankings|bold|surprises?)\b"
    # 「Three for…」「Four surprise entrants」처럼 숫자로 여는 목록 글
    r"|:\s*(?:two|three|four|five|six|seven|eight|nine|ten|\d+)\b",
    re.I,
)

#: 대회 표시 이름 끝의 연도·회차를 뗀다 — `Royal Rumble 2027` → `Royal Rumble`.
_TRAILING_NUMBER = re.compile(r"(\s+\d+)+$")


@dataclass(frozen=True)
class UpcomingEvent:
    slug: str
    label: str
    start_date: date | None
    participants: tuple[str, ...]


@dataclass(frozen=True)
class PressHeadline:
    url: str
    title: str
    category: str | None
    published_at: datetime
    #: 수집 때 본문에서 뽑은 명부 이름. 제목이 이름을 감춘 기사를 잇는다.
    body_names: tuple[str, ...] = ()


@dataclass(frozen=True)
class PressPick:
    url: str
    title: str
    event_slug: str
    matched: tuple[str, ...]


def event_base_name(label: str) -> str:
    return _TRAILING_NUMBER.sub("", label.strip())


def _matched_terms(headline: PressHeadline, event: UpcomingEvent) -> tuple[str, ...]:
    terms = [*event.participants, event_base_name(event.label)]
    body = {name.casefold() for name in headline.body_names}
    hits: list[str] = []
    for term in terms:
        if not term or term in hits:
            continue
        if mentions(term, headline.title) or term.casefold() in body:
            hits.append(term)
    return tuple(hits)


def select_pre_event_press(
    headlines: Iterable[PressHeadline],
    events: Iterable[UpcomingEvent],
    *,
    today: date,
    already_ingested: frozenset[str] = frozenset(),
    window_days: int = DEFAULT_WINDOW_DAYS,
    limit: int = DEFAULT_DAILY_LIMIT,
) -> list[PressPick]:
    open_events = [
        e
        for e in events
        if e.start_date is not None and 0 < (e.start_date - today).days <= window_days
    ]
    if not open_events or limit <= 0:
        return []

    scored: list[tuple[int, datetime, PressPick]] = []
    seen: set[str] = set()
    for headline in headlines:
        if headline.url in already_ingested or headline.url in seen:
            continue
        if headline.category != "news" or _OPINION.search(headline.title):
            continue
        best: tuple[int, PressPick] | None = None
        for event in open_events:
            assert event.start_date is not None
            if headline.published_at.date() >= event.start_date:
                continue
            matched = _matched_terms(headline, event)
            if matched and (best is None or len(matched) > best[0]):
                best = (
                    len(matched),
                    PressPick(headline.url, headline.title, event.slug, matched),
                )
        if best is not None:
            seen.add(headline.url)
            scored.append((best[0], headline.published_at, best[1]))

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [pick for _, _, pick in scored[:limit]]
