"""벨트 하나의 역대 재위 — 화면이 읽을 일수와 요약을 센다. 순수 함수만 있다.

## 지금 재위의 일수는 읽는 쪽이 센다

`title_reigns.days_held`는 **끝난 재위만** 값이 있다(위키 표가 그렇다). 지금 재위는
`won_on`부터 오늘까지를 여기서 센다 — 적재 시점에 세어 두면 하루만 지나도 틀린다.

## 모르는 것은 모른다

날이 없는 옛 기록(`won_on`이 `NULL`)은 일수를 지어내지 않는다. 그런 행은 최장 재위
후보에서 빠지고, 빠진 수(`undated`)를 함께 돌려줘 화면이 분모를 적게 한다.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class TitleReignEntry:
    """`title_reigns` 한 행 — 문서 순서(`sort_order`)대로 온다."""

    sort_order: int
    champion: str | None
    is_vacancy: bool
    reign_number: int | None
    won_on: date | None
    days_held: int | None
    is_current: bool
    event: str | None
    location: str | None


@dataclass(frozen=True)
class LongestReign:
    champion: str
    days: int
    #: 지금도 이어지는 재위면 참 — 숫자가 내일 늘어난다.
    is_current: bool


@dataclass(frozen=True)
class ReignSummary:
    #: 공석을 뺀 재위 수.
    reign_count: int
    #: 서로 다른 챔피언(태그팀은 팀 이름 하나로 센다).
    champion_count: int
    #: 일수를 아는 재위 중 가장 긴 것. 하나도 모르면 `None`.
    longest: LongestReign | None
    #: 가장 많이 든 챔피언들 — 동률이면 전부.
    most_reigns: tuple[str, ...]
    most_reigns_count: int
    #: 일수를 몰라 최장 재위 후보에서 빠진 재위 수.
    undated: int


def reign_days(entry: TitleReignEntry, today: date) -> int | None:
    """그 재위의 일수. 끝난 재위는 표의 값, 지금 재위는 오늘까지, 모르면 `None`."""
    if entry.days_held is not None:
        return entry.days_held
    if entry.is_current and entry.won_on is not None and entry.won_on <= today:
        return (today - entry.won_on).days
    return None


def summarize_reigns(
    entries: list[TitleReignEntry], today: date
) -> ReignSummary | None:
    """공석이 아닌 재위가 하나도 없으면 `None` — 0으로 채운 요약을 만들지 않는다."""
    reigns = [e for e in entries if not e.is_vacancy and e.champion]
    if not reigns:
        return None

    longest: LongestReign | None = None
    undated = 0
    for entry in reigns:
        days = reign_days(entry, today)
        if days is None:
            undated += 1
            continue
        # 동률이면 먼저 세운 기록(문서 앞쪽)을 남긴다.
        if longest is None or days > longest.days:
            longest = LongestReign(
                champion=entry.champion or "",
                days=days,
                is_current=entry.is_current,
            )

    counts = Counter(entry.champion for entry in reigns if entry.champion)
    top = max(counts.values())
    # 문서 순서(처음 든 순)로 세운다 — 이름순은 뜻이 없다.
    most = tuple(name for name in counts if counts[name] == top)

    return ReignSummary(
        reign_count=len(reigns),
        champion_count=len(counts),
        longest=longest,
        most_reigns=most,
        most_reigns_count=top,
        undated=undated,
    )
