"""주목도 급상승의 **근거** — 왜 올랐는지를 지어내지 않고 가진 기록에서만 찾는다.

두 갈래다.

- **꼬리표**: 우리 DB에 그 주에 일어난 일이 있을 때만 붙는다 — 타이틀을 따거나
  잃었다, PLE에 나왔다·이겼다. 주간 TV 쇼·부상·계약 소식은 DB에 없어서 꼬리표가
  없는 주가 많다. 그게 정상이다(없는 근거를 만들지 않는다).
- **헤드라인**: 허용한 레슬링 매체 RSS에서 모은 제목 중 그 주에 나왔고 제목에 선수
  이름이 있는 것. 제목과 출처·링크만 보여 준다 — 요약하지 않는다. 제목에 이름이 있는
  기사가 하나도 없을 때만 **본문(RSS 요약)에 이름이 나온 기사**로 내려간다 — 정체를
  감춘 가면 선수 기사처럼 제목이 이름을 일부러 피하는 경우다(2026-12-28 Josh Briggs ×11.5).
  본문 글은 저장하지 않고 수집할 때 찾은 명부 이름(`body_names`)만 둔다. 화면은 이것을
  「본문에서 언급」으로 따로 표시한다 — 지나가는 언급일 수 있어서다.

이름 판정은 **단어 경계**로 한다. 그냥 포함 검사면 `Penta`가 `Pentagon`에,
`Bayley`가 다른 낱말 일부에 걸린다. 대소문자와 악센트(`Fénix`↔`Fenix`)는 무시한다.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date, datetime


def _fold(text: str) -> str:
    """악센트를 벗기고 소문자로 — 매체마다 `Bálor`/`Balor`를 섞어 쓴다.

    둥근 따옴표도 곧은 것으로 편다 — 명부는 `Tony D'Angelo`, 기사는 `D’Angelo`다.
    """
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def mentions(name: str, text: str) -> bool:
    """`text`가 `name`을 **온전한 단어로** 언급하는가."""
    needle = _fold(name).strip()
    if not needle:
        return False
    pattern = r"(?<![0-9a-z])" + re.escape(needle) + r"(?![0-9a-z])"
    return re.search(pattern, _fold(text)) is not None


def mentions_any(names: tuple[str, ...] | list[str], text: str) -> bool:
    """이름 중 하나라도 — 본명과 지금 활동명(가면 기믹)을 함께 볼 때."""
    return any(mentions(name, text) for name in names)


@dataclass(frozen=True)
class TitleChange:
    belt_name: str
    #: 위키 표의 보유자 문자열 — 태그팀이면 `"The MFTs (Tama Tonga and Talla Tonga)"`.
    champion: str
    won_on: date
    #: 이 재위가 끝낸 직전 보유자(공석이었거나 첫 행이면 `None`).
    previous_champion: str | None


@dataclass(frozen=True)
class PleAppearance:
    event_label: str
    event_date: date
    #: 카드에 적힌 이름을 모두 이어 붙인 글 — 여기서 선수를 찾는다.
    card_text: str
    winner_name: str | None


@dataclass(frozen=True)
class Headline:
    source: str
    title: str
    url: str
    published_at: datetime
    #: 기계 번역 제목 — 아직 번역 전이거나 실패했으면 `None`(화면은 원문을 낸다).
    title_ko: str | None = None
    #: `headline_classifier` 결과 — `None`이면 화면에 내지 않는 제목이다.
    category: str | None = None
    show: str | None = None
    #: 수집할 때 RSS 본문(요약)에서 찾은 명부 이름 — 본문 글 자체는 두지 않는다.
    body_names: tuple[str, ...] = ()
    #: 수집 중에만 들고 있는 본문 글 — 이름을 뽑은 뒤 버린다(표에 칸이 없다).
    summary: str | None = None
    #: `headlines_for` 가 어디서 이름을 찾았는지 — `title` · `body`.
    matched_in: str = "title"


def names_in_text(
    names: list[str] | tuple[str, ...], text: str | None
) -> tuple[str, ...]:
    """`text` 가 온전한 낱말로 언급하는 이름들 — 명부 순서 그대로, 중복 없이."""
    if not text:
        return ()
    folded = _fold(text)
    found: list[str] = []
    for name in names:
        needle = _fold(name).strip()
        if not needle or needle not in folded:
            continue  # 정규식 전에 싼 포함 검사로 거른다 — 명부가 230명이다.
        if mentions(name, text) and name not in found:
            found.append(name)
    return tuple(found)


@dataclass(frozen=True)
class RiserTag:
    #: `title_won` · `title_lost` · `ple_win` · `ple_match`
    kind: str
    label: str
    on: date


def tags_for(
    name: str,
    *,
    title_changes: list[TitleChange],
    appearances: list[PleAppearance],
    aliases: tuple[str, ...] = (),
) -> list[RiserTag]:
    """그 주에 이 선수에게 일어난 일 — 날짜순. 같은 대회는 승리 하나로 접는다.

    `aliases`는 지금 활동명 — 카드·재위 표에는 그 이름으로 적힌다.
    """
    names = (name, *aliases)
    tags: list[RiserTag] = []
    for change in title_changes:
        if mentions_any(names, change.champion):
            tags.append(
                RiserTag("title_won", f"{change.belt_name} 획득", change.won_on)
            )
        elif change.previous_champion and mentions_any(names, change.previous_champion):
            tags.append(
                RiserTag("title_lost", f"{change.belt_name} 상실", change.won_on)
            )
    for ple in appearances:
        if not mentions_any(names, ple.card_text):
            continue
        if ple.winner_name and mentions_any(names, ple.winner_name):
            tags.append(RiserTag("ple_win", f"{ple.event_label} 승리", ple.event_date))
        else:
            tags.append(
                RiserTag("ple_match", f"{ple.event_label} 출전", ple.event_date)
            )
    # 같은 날·같은 대회에서 두 경기에 나왔으면 한 번만 적는다.
    seen: set[tuple[str, str]] = set()
    unique: list[RiserTag] = []
    for tag in sorted(tags, key=lambda t: (t.on, t.kind)):
        if (tag.kind, tag.label) in seen:
            continue
        seen.add((tag.kind, tag.label))
        unique.append(tag)
    return unique


def headlines_for(
    name: str,
    headlines: list[Headline],
    *,
    limit: int = 3,
    aliases: tuple[str, ...] = (),
) -> list[Headline]:
    """제목에 이름(또는 지금 활동명)이 있는 기사 — 최신순, 같은 제목은 하나만.

    제목에서 하나도 못 찾았을 때만 본문 이름(`body_names`)으로 내려가고, 그렇게 고른
    기사는 `matched_in="body"` 로 돌려준다. 제목 근거와 섞지 않는다 — 제목에 이름이
    있는 기사가 하나라도 있으면 그쪽이 더 곧은 근거다.
    """
    names = (name, *aliases)
    folded_names = {_fold(n) for n in names}

    def pick(matches: Callable[[Headline], bool]) -> list[Headline]:
        picked: list[Headline] = []
        seen_titles: set[str] = set()
        for headline in sorted(headlines, key=lambda h: h.published_at, reverse=True):
            if not matches(headline):
                continue
            key = _fold(headline.title)
            if key in seen_titles:
                continue
            seen_titles.add(key)
            picked.append(headline)
            if len(picked) >= limit:
                break
        return picked

    in_title = pick(lambda h: mentions_any(names, h.title))
    if in_title:
        return in_title
    in_body = pick(lambda h: any(_fold(n) in folded_names for n in h.body_names))
    return [replace(h, matched_in="body") for h in in_body]
