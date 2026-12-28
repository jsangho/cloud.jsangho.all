"""위키 조회수 주목도 — 이번 주 대 지난주. 순수 함수만 있다.

## 작은 분모를 걸러낸다

지난주 30회가 이번 주 300회가 되면 10배지만 아무도 주목한 게 아니다. 그래서 지난주
합계가 `min_baseline` 아래인 선수는 순위에 넣지 않는다.

## 두 주 모두 이레가 다 찬 선수만 센다

수집을 뒤늦게 시작한 선수는 지난주가 사흘치뿐일 수 있다 — 그러면 급상승이 아니라
빈칸이 만든 착시다. 하루라도 빠진 선수는 뺀다.

## 기준 날은 "오늘"이 아니라 받아 둔 마지막 날이다

조회수는 하루 늦게 확정된다. 오늘 기준으로 자르면 이번 주가 늘 엿새치가 된다.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta

WEEK_DAYS = 7


@dataclass(frozen=True)
class WeekTotal:
    """한 선수의 한 주 — 합계와 실제로 값이 있던 날 수."""

    views: int
    days: int


@dataclass(frozen=True)
class WeekWindows:
    current_start: date
    current_end: date
    previous_start: date
    previous_end: date


@dataclass(frozen=True)
class PageviewRiser:
    wrestler_name: str
    current_views: int
    previous_views: int
    #: `current / previous` — 2.0이면 두 배.
    ratio: float


def week_windows(latest_day: date) -> WeekWindows:
    """`latest_day`로 끝나는 이레와 그 앞 이레. 양 끝을 포함한다."""
    current_start = latest_day - timedelta(days=WEEK_DAYS - 1)
    previous_end = current_start - timedelta(days=1)
    return WeekWindows(
        current_start=current_start,
        current_end=latest_day,
        previous_start=previous_end - timedelta(days=WEEK_DAYS - 1),
        previous_end=previous_end,
    )


def rank_risers(
    current: Mapping[str, WeekTotal],
    previous: Mapping[str, WeekTotal],
    *,
    min_baseline: int,
    limit: int,
) -> tuple[list[PageviewRiser], int]:
    """오른 선수를 배율순으로. 두 번째 값은 **비교 대상이 된 선수 수**(분모)다.

    비교 대상 = 두 주가 다 차 있고 지난주가 기준 이상인 선수. 오르지 않은 선수도
    여기에는 들어간다 — "몇 명 중 몇 위"의 몇 명이다.
    """
    eligible: list[PageviewRiser] = []
    for name, now in current.items():
        before = previous.get(name)
        if before is None:
            continue
        if now.days < WEEK_DAYS or before.days < WEEK_DAYS:
            continue
        if before.views < min_baseline:
            continue
        eligible.append(
            PageviewRiser(
                wrestler_name=name,
                current_views=now.views,
                previous_views=before.views,
                ratio=now.views / before.views,
            )
        )

    rising = [r for r in eligible if r.current_views > r.previous_views]
    rising.sort(key=lambda r: (-r.ratio, -r.current_views, r.wrestler_name))
    return rising[:limit], len(eligible)
