"""헤드라인 유스케이스 — 허용 매체 RSS에서 모은 제목을 최신순으로."""

from __future__ import annotations

import logging

from kayfabe.app.dtos.wiki_pageviews_dto import (
    HeadlinePageResponse,
    RiserHeadlineResponse,
)
from kayfabe.app.ports.input.headlines_use_case import HeadlinesUseCase
from kayfabe.app.ports.output.headline_read_repository import (
    HeadlineQuery,
    HeadlineReadRepository,
)

logger = logging.getLogger("uvicorn.error")


class HeadlinesInteractor(HeadlinesUseCase):
    def __init__(self, *, repository: HeadlineReadRepository) -> None:
        self._repository = repository

    async def search(self, query: HeadlineQuery) -> HeadlinePageResponse:
        logger.info(
            "[HeadlinesInteractor] search | category=%s show=%s name=%s offset=%d",
            query.category,
            query.show,
            query.name,
            query.offset,
        )
        items, total = await self._repository.search(query)
        return HeadlinePageResponse(
            items=[
                RiserHeadlineResponse(
                    source=h.source,
                    title=h.title,
                    url=h.url,
                    published_at=h.published_at.isoformat(),
                    title_ko=h.title_ko,
                    category=h.category,
                    show=h.show,
                )
                for h in items
            ],
            total=total,
        )
