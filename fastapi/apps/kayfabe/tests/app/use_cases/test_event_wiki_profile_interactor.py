"""대회 위키 첫머리 유스케이스 — 가짜 읽기 포트."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from kayfabe.app.ports.output.event_wiki_profile_read_repository import (
    EventWikiProfileReadRepository,
)
from kayfabe.app.use_cases.event_wiki_profile_interactor import (
    EventWikiProfileInteractor,
)
from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile

PROFILE = EventWikiProfile(
    event_slug="summerslam",
    article_title="SummerSlam (2026)",
    article_url="https://en.wikipedia.org/wiki/SummerSlam_(2026)",
    revision_id=1392451850,
    lead_text="The 2026 SummerSlam was a two-part event.",
    lead_hash="h",
    summary_ko="2026 SummerSlam은 이틀짜리 대회다.",
    summary_model="m",
    fetched_at=datetime(2026, 12, 29, 3, 0, tzinfo=UTC),
)


class _Repo(EventWikiProfileReadRepository):
    def __init__(self) -> None:
        self.asked: list[str] = []

    async def find(self, event_slug: str) -> EventWikiProfile | None:
        self.asked.append(event_slug)
        return PROFILE if event_slug == "summerslam" else None


@pytest.mark.asyncio
async def test_maps_entity_to_response() -> None:
    repo = _Repo()
    out = await EventWikiProfileInteractor(repository=repo).get_profile(" summerslam ")
    assert repo.asked == ["summerslam"]
    assert out is not None
    assert out.slug == "summerslam"
    assert out.title == "SummerSlam (2026)"
    assert out.url == "https://en.wikipedia.org/wiki/SummerSlam_(2026)"
    assert out.revision == 1392451850
    assert out.summary_ko == "2026 SummerSlam은 이틀짜리 대회다."
    assert out.fetched_at == "2026-12-29T03:00:00+00:00"


@pytest.mark.asyncio
async def test_missing_is_none() -> None:
    assert await EventWikiProfileInteractor(repository=_Repo()).get_profile("x") is None
