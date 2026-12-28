"""선수 위키 조회수 유스케이스 — 기록 페이지의 관심도 선과 주간 급상승 목록."""

from __future__ import annotations

import logging
from datetime import timedelta

from kayfabe.app.dtos.wiki_pageviews_dto import (
    PageviewPointResponse,
    PageviewRiserResponse,
    PageviewRisersResponse,
    WrestlerPageviewsResponse,
)
from kayfabe.app.ports.input.wiki_pageviews_use_case import WikiPageviewsUseCase
from kayfabe.app.ports.output.wiki_pageview_read_repository import (
    WikiPageviewReadRepository,
)
from kayfabe.domain.services.pageview_trend import WEEK_DAYS, rank_risers, week_windows

logger = logging.getLogger("uvicorn.error")

#: 지난주 합계가 이보다 적은 선수는 급상승 순위에 넣지 않는다(하루 평균 약 143회).
#: 작은 분모의 배율은 주목이 아니라 잡음이다.
MIN_BASELINE_WEEKLY_VIEWS = 1000


class WikiPageviewsInteractor(WikiPageviewsUseCase):
    def __init__(
        self,
        *,
        repository: WikiPageviewReadRepository,
        min_baseline: int = MIN_BASELINE_WEEKLY_VIEWS,
    ) -> None:
        self._repository = repository
        self._min_baseline = min_baseline

    async def get_wrestler_pageviews(
        self, wrestler_name: str, *, days: int = 90
    ) -> WrestlerPageviewsResponse | None:
        logger.info(
            "[WikiPageviewsInteractor] get_wrestler_pageviews | name=%s days=%d",
            wrestler_name,
            days,
        )
        # 끝은 "오늘"이 아니라 표 전체의 마지막 날이다 — 조회수는 하루 늦게 확정된다.
        end = await self._repository.latest_collected_day()
        if end is None:
            return None
        start = end - timedelta(days=days - 1)
        points = await self._repository.daily_views(wrestler_name, start, end)
        if not points:
            return None

        week_start = end - timedelta(days=WEEK_DAYS - 1)
        week = [views for day, views in points if day >= week_start]
        return WrestlerPageviewsResponse(
            wrestler_name=wrestler_name,
            start=start.isoformat(),
            end=end.isoformat(),
            points=[
                PageviewPointResponse(day=day.isoformat(), views=views)
                for day, views in points
            ],
            week_total=sum(week),
            week_days=len(week),
        )

    async def list_risers(self, *, limit: int = 10) -> PageviewRisersResponse:
        logger.info("[WikiPageviewsInteractor] list_risers | limit=%d", limit)
        latest = await self._repository.latest_collected_day()
        if latest is None:
            return PageviewRisersResponse(
                current_start=None,
                current_end=None,
                previous_start=None,
                previous_end=None,
                min_baseline=self._min_baseline,
                compared=0,
                risers=[],
            )

        windows = week_windows(latest)
        current = await self._repository.totals_between(
            windows.current_start, windows.current_end
        )
        previous = await self._repository.totals_between(
            windows.previous_start, windows.previous_end
        )
        risers, compared = rank_risers(
            current, previous, min_baseline=self._min_baseline, limit=limit
        )
        return PageviewRisersResponse(
            current_start=windows.current_start.isoformat(),
            current_end=windows.current_end.isoformat(),
            previous_start=windows.previous_start.isoformat(),
            previous_end=windows.previous_end.isoformat(),
            min_baseline=self._min_baseline,
            compared=compared,
            risers=[
                PageviewRiserResponse(
                    wrestler_name=r.wrestler_name,
                    current_views=r.current_views,
                    previous_views=r.previous_views,
                    ratio=round(r.ratio, 3),
                )
                for r in risers
            ],
        )
