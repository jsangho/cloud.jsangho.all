"""대회 위키 첫머리 유스케이스 — 수집 스크립트가 채운 행을 그대로 낸다."""

from __future__ import annotations

import logging

from kayfabe.app.dtos.event_wiki_profile_dto import EventWikiProfileResponse
from kayfabe.app.ports.input.event_wiki_profile_use_case import (
    EventWikiProfileUseCase,
)
from kayfabe.app.ports.output.event_wiki_profile_read_repository import (
    EventWikiProfileReadRepository,
)

logger = logging.getLogger("uvicorn.error")


class EventWikiProfileInteractor(EventWikiProfileUseCase):
    def __init__(self, *, repository: EventWikiProfileReadRepository) -> None:
        self._repository = repository

    async def get_profile(self, event_slug: str) -> EventWikiProfileResponse | None:
        logger.info("[EventWikiProfileInteractor] get_profile | slug=%s", event_slug)
        profile = await self._repository.find(event_slug.strip())
        if profile is None:
            return None
        return EventWikiProfileResponse(
            slug=profile.event_slug,
            title=profile.article_title,
            url=profile.article_url,
            revision=profile.revision_id,
            summary_ko=profile.summary_ko,
            fetched_at=(profile.fetched_at.isoformat() if profile.fetched_at else None),
        )
