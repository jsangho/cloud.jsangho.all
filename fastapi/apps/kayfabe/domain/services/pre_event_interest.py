"""대회 전 위키 관심도 — 예측 프롬프트에 붙이는 조회수 요약. 순수 함수만 있다.

## 시점 고정이 이 모듈의 존재 이유다

예측 근거는 **대회 전에 알 수 있었던 것**이어야 한다. 조회수는 날짜가 붙은 값이라
날짜로 자르면 시점이 맞는다. 자르는 날(`cutoff`)은 둘 중 이른 날이고 **그날은 뺀다.**

- **대회일** — 대회 당일 조회수에는 방송 뒤 몇 시간이 섞일 수 있다. 미국 저녁 방송은
  UTC로 다음 날 새벽이지만, 2일 대회나 낮 대회에서는 그날 안에 결과가 나온다. 배당의
  `pre_event_quotes`도 같은 날 관측을 버린다 — 날짜만으로 방송 전인지 가릴 수 없다.
  실측: 공석 발표 다음 날 Iyo Sky 조회수가 3배가 됐다 — 결과는 조회수를 움직인다.
- **생성일** — 조회수는 하루가 끝나야 확정된다. 생성하는 날의 값은 아직 없다.

**대회일을 모르면 아무것도 내지 않는다.** 생성일만으로 자르면, 대회 뒤에 다시
생성할 때 결과가 만든 급등이 그대로 들어간다. 앞인지 뒤인지 모르면 쓰지 않는다.

## 무엇을 내는가

`cutoff` 직전 이레의 합과 그 앞 이레의 합. 하루라도 빈 선수는 내지 않는다 —
빈칸이 만든 배율은 주목이 아니라 착시다(`pageview_trend.rank_risers`와 같은 규칙).

**포트가 범위를 지켜 줄 것이라 믿지 않는다.** 요약 함수가 `cutoff` 이후 날을 직접
걸러 낸다 — 시점 고정은 어댑터의 SQL이 아니라 여기서 보장되고, 테스트도 여기를 잡는다.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

#: 비교하는 한 구간의 길이(날).
INTEREST_WINDOW_DAYS = 7


@dataclass(frozen=True)
class WikiInterest:
    """한 선택지의 대회 전 위키 관심도."""

    name: str
    #: `recent_start`~`recent_end`(양 끝 포함) 이레 합계.
    recent_views: int
    #: 그 앞 이레 합계.
    previous_views: int
    recent_start: date
    recent_end: date

    @property
    def ratio(self) -> float | None:
        """`recent / previous`. 앞 이레가 0이면 배율이 없다."""
        if self.previous_views <= 0:
            return None
        return self.recent_views / self.previous_views


def interest_cutoff(event_date: date | None, generated_on: date) -> date | None:
    """이 날 **전날까지만** 쓴다. 대회일을 모르면 `None` — 쓰지 않는다."""
    if event_date is None:
        return None
    return min(event_date, generated_on)


def interest_span(cutoff: date) -> tuple[date, date]:
    """읽어 올 범위(양 끝 포함) — 두 구간을 합친 열나흘, `cutoff` 전날로 끝난다."""
    end = cutoff - timedelta(days=1)
    start = cutoff - timedelta(days=2 * INTEREST_WINDOW_DAYS)
    return start, end


def summarize_interest(
    name: str, daily: Iterable[tuple[date, int]], cutoff: date
) -> WikiInterest | None:
    """날짜별 조회수 → 요약. 두 구간 중 하나라도 이레가 안 차면 `None`."""
    start, end = interest_span(cutoff)
    recent_start = cutoff - timedelta(days=INTEREST_WINDOW_DAYS)

    recent: dict[date, int] = {}
    previous: dict[date, int] = {}
    for day, views in daily:
        # **시점 고정.** `cutoff`와 그 뒤는 대회 뒤일 수 있으므로 버린다.
        if day < start or day > end:
            continue
        bucket = recent if day >= recent_start else previous
        bucket[day] = bucket.get(day, 0) + views

    if len(recent) < INTEREST_WINDOW_DAYS or len(previous) < INTEREST_WINDOW_DAYS:
        return None
    return WikiInterest(
        name=name,
        recent_views=sum(recent.values()),
        previous_views=sum(previous.values()),
        recent_start=recent_start,
        recent_end=end,
    )
