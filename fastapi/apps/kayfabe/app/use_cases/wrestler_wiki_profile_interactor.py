"""선수 위키 프로필 유스케이스 — 수집 스크립트가 채운 행을 그대로 낸다."""

from __future__ import annotations

import logging

from kayfabe.app.dtos.wrestler_wiki_profile_dto import WrestlerWikiProfileResponse
from kayfabe.app.ports.input.wrestler_wiki_profile_use_case import (
    WrestlerWikiProfileUseCase,
)
from kayfabe.app.ports.output.wrestler_wiki_profile_read_repository import (
    WrestlerWikiProfileReadRepository,
)

logger = logging.getLogger("uvicorn.error")


class WrestlerWikiProfileInteractor(WrestlerWikiProfileUseCase):
    def __init__(self, *, repository: WrestlerWikiProfileReadRepository) -> None:
        self._repository = repository

    async def get_profile(
        self, wrestler_name: str
    ) -> WrestlerWikiProfileResponse | None:
        logger.info(
            "[WrestlerWikiProfileInteractor] get_profile | name=%s", wrestler_name
        )
        profile = await self._repository.find(wrestler_name.strip())
        if profile is None:
            return None
        return WrestlerWikiProfileResponse(
            name=profile.wrestler_name,
            title=profile.article_title,
            url=profile.article_url,
            revision=profile.revision_id,
            ring_names=list(profile.ring_names),
            debut=profile.debut,
            retired=profile.retired,
            summary_ko=profile.summary_ko,
            fetched_at=(profile.fetched_at.isoformat() if profile.fetched_at else None),
        )
