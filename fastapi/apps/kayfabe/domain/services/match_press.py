"""경기별 「AI가 읽은 대회 전 보도」 — 코퍼스에 든 기사를 경기에 붙인다 (2026-12-30).

`pre_event_press.py` 가 **무엇을 코퍼스에 넣을지** 고른다면, 이 모듈은 **이미 들어간 것 중
그 경기의 근거였을 수 있는 것**을 화면에 보여 주려고 고른다. 예측이 무엇을 읽고 나왔는지가
드러나야 「근거를 보여 준다」가 말이 된다.

## 규칙

1. **대회 시작 전에 수집된 문서만.** 계보를 수집 시각으로 잡으므로(§13-Q8) 그 뒤에 들어온
   것은 예측의 근거가 될 수 없었다.
2. **대회 전 45일 안에 수집된 것만.** 같은 이름을 언급해도 몇 달 전 기사는 이 대회 얘기가 아니다.
3. **보도만.** 위키백과와 wwe.com 선수 프로필은 늘 있는 배경 문서라 뺀다.
4. **제목이 그 경기 참가자를 언급해야 한다.** 본문 언급까지 세면 「주간 소식 모음」이 모든
   경기에 붙는다.

순수 함수다 — DB는 어댑터가 맡는다.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime

from kayfabe.domain.services.pre_event_press import DEFAULT_WINDOW_DAYS
from kayfabe.domain.services.riser_reasons import mentions

#: 경기 하나에 붙이는 기사 수 — 카드 아래 몇 줄이면 충분하다.
DEFAULT_PER_MATCH = 3

#: 한 칸에 여러 사람이 들어가는 구분자. `—`(em dash)는 **팀 이름과 명단을 가르고**,
#: 나머지는 명단 안을 가른다.
#:
#: 셋으로 나누지 않으면 트리오스·워게임즈 카드에서 이름이 하나도 안 뽑힌다 —
#: 예전에는 `&`만 봤으므로 `Las Tóxicas — Flammer, La Hiedra, Maravilla`가 통째로
#: 한 이름이 되어 위키 확인에서 버려졌다.
_NAME_SEPARATORS = ("—", "&", ",")
_BACKGROUND_DOMAINS = ("wikipedia.org",)
_BACKGROUND_PATHS = ("/superstars/",)


@dataclass(frozen=True)
class CorpusDocument:
    url: str
    title: str
    domain: str
    collected_at: datetime


@dataclass(frozen=True)
class MatchCard:
    match_key: str
    card_json: str


@dataclass(frozen=True)
class MatchPress:
    match_key: str
    articles: tuple[CorpusDocument, ...]


def card_competitor_names(card_json: str) -> list[str]:
    """카드에서 이름을 뽑는다. `팀 — A, B & C` 는 **팀까지 넷**으로 나눈다."""
    card = json.loads(card_json or "{}")
    if card.get("format") == "multi":
        raw = [c.get("name", "") for c in card.get("competitors", [])]
    else:
        raw = [
            card.get("left", {}).get("name", ""),
            card.get("right", {}).get("name", ""),
        ]
    names: list[str] = []
    for entry in raw:
        parts = [(entry or "").replace(" and ", " & ")]
        for sep in _NAME_SEPARATORS:
            parts = [piece for part in parts for piece in part.split(sep)]
        for part in parts:
            name = part.strip()
            if name and name not in names:
                names.append(name)
    return names


def _is_press(doc: CorpusDocument) -> bool:
    if any(doc.domain.endswith(d) for d in _BACKGROUND_DOMAINS):
        return False
    return not any(p in doc.url for p in _BACKGROUND_PATHS)


def press_by_match(
    documents: Iterable[CorpusDocument],
    matches: Iterable[MatchCard],
    *,
    event_start: date,
    window_days: int = DEFAULT_WINDOW_DAYS,
    per_match: int = DEFAULT_PER_MATCH,
) -> list[MatchPress]:
    eligible = [
        doc
        for doc in documents
        if doc.title
        and _is_press(doc)
        and 0 < (event_start - doc.collected_at.date()).days <= window_days
    ]
    eligible.sort(key=lambda doc: doc.collected_at, reverse=True)

    result: list[MatchPress] = []
    for match in matches:
        names = card_competitor_names(match.card_json)
        picked: list[CorpusDocument] = []
        for doc in eligible:
            if any(mentions(name, doc.title) for name in names):
                picked.append(doc)
                if len(picked) >= per_match:
                    break
        if picked:
            result.append(MatchPress(match.match_key, tuple(picked)))
    return result
