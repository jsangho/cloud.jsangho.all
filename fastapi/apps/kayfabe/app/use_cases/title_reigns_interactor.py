"""벨트별 역대 재위 유스케이스."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta

from kayfabe.app.dtos.title_reigns_dto import (
    BeltReignsResponse,
    LongestReignResponse,
    TitleReignRowResponse,
    TitleReignSummaryResponse,
)
from kayfabe.app.ports.input.title_reigns_use_case import TitleReignsUseCase
from kayfabe.app.ports.output.title_reign_read_repository import (
    TitleReignReadRepository,
)
from kayfabe.domain.services.title_reign_summary import reign_days, summarize_reigns

logger = logging.getLogger("uvicorn.error")


def _today_kst() -> date:
    """생일 보드와 같이 **KST**로 센다 — 보는 사람이 한국에 있다."""
    return (datetime.now(UTC) + timedelta(hours=9)).date()


class TitleReignsInteractor(TitleReignsUseCase):
    def __init__(
        self,
        *,
        repository: TitleReignReadRepository,
        today: Callable[[], date] = _today_kst,
    ) -> None:
        self._repository = repository
        self._today = today

    async def get_belt_reigns(self, belt_name: str) -> BeltReignsResponse:
        logger.info("[TitleReignsInteractor] get_belt_reigns | belt=%s", belt_name)
        today = self._today()
        rows = await self._repository.list_by_belt(belt_name)
        if rows is None:
            return BeltReignsResponse(
                belt_name=belt_name,
                today=today.isoformat(),
                source_title=None,
                source_revision=None,
                reigns=[],
                summary=None,
            )

        summary = summarize_reigns(rows.entries, today)
        return BeltReignsResponse(
            belt_name=belt_name,
            today=today.isoformat(),
            source_title=rows.source_title,
            source_revision=rows.source_revision,
            reigns=[
                TitleReignRowResponse(
                    order=e.sort_order,
                    champion=e.champion,
                    is_vacancy=e.is_vacancy,
                    reign_number=e.reign_number,
                    won_on=e.won_on.isoformat() if e.won_on else None,
                    # 공석 기간의 일수는 재위가 아니라 세지 않는다.
                    days=None if e.is_vacancy else reign_days(e, today),
                    is_current=e.is_current,
                    event=e.event,
                    location=e.location,
                )
                for e in rows.entries
            ],
            summary=None
            if summary is None
            else TitleReignSummaryResponse(
                reign_count=summary.reign_count,
                champion_count=summary.champion_count,
                longest=None
                if summary.longest is None
                else LongestReignResponse(
                    champion=summary.longest.champion,
                    days=summary.longest.days,
                    is_current=summary.longest.is_current,
                ),
                most_reigns=summary.most_reigns,
                most_reigns_count=summary.most_reigns_count,
                undated=summary.undated,
            ),
        )
