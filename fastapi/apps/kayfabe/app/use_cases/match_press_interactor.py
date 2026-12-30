"""경기별 대회 전 보도 유스케이스 — 고르는 규칙은 `domain/services/match_press.py`."""

from __future__ import annotations

import logging

from kayfabe.app.dtos.match_press_dto import (
    EventPressResponse,
    MatchPressResponse,
    PressArticleResponse,
)
from kayfabe.app.ports.input.match_press_use_case import MatchPressUseCase
from kayfabe.app.ports.output.match_press_read_repository import (
    MatchPressReadRepository,
)
from kayfabe.domain.services.match_press import press_by_match

logger = logging.getLogger("uvicorn.error")


class MatchPressInteractor(MatchPressUseCase):
    def __init__(self, *, repository: MatchPressReadRepository) -> None:
        self._repository = repository

    async def get_event_press(self, event_slug: str) -> EventPressResponse | None:
        logger.info("[MatchPressInteractor] get_event_press | slug=%s", event_slug)
        found = await self._repository.event_cards(event_slug.strip())
        if found is None:
            return None
        start, cards = found
        documents = await self._repository.corpus_documents(before=start)
        picks = press_by_match(documents, cards, event_start=start)
        return EventPressResponse(
            slug=event_slug,
            matches=[
                MatchPressResponse(
                    match_key=pick.match_key,
                    articles=[
                        PressArticleResponse(
                            title=doc.title,
                            url=doc.url,
                            source=doc.domain,
                            collected_at=doc.collected_at.isoformat(),
                        )
                        for doc in pick.articles
                    ],
                )
                for pick in picks
            ],
        )
