"""선수 위키 조회수 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.wiki_pageviews_dto import (
    PageviewRisersResponse,
    WrestlerPageviewsResponse,
)


class WikiPageviewsUseCase(ABC):
    @abstractmethod
    async def get_wrestler_pageviews(
        self, wrestler_name: str, *, days: int = 90
    ) -> WrestlerPageviewsResponse | None:
        """최근 `days`일. 그 창에 값이 하나도 없으면 `None`."""
        ...

    @abstractmethod
    async def list_risers(self, *, limit: int = 10) -> PageviewRisersResponse:
        """이번 주(받아 둔 마지막 날까지 이레)가 지난주보다 많이 오른 선수."""
        ...
