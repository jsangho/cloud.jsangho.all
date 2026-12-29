"""선수 위키 프로필 유스케이스 — 가짜 읽기 포트."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from kayfabe.app.ports.output.wrestler_wiki_profile_read_repository import (
    WrestlerWikiProfileReadRepository,
)
from kayfabe.app.use_cases.wrestler_wiki_profile_interactor import (
    WrestlerWikiProfileInteractor,
)
from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile

PROFILE = WrestlerWikiProfile(
    wrestler_name="Penta",
    article_title="Pentagón Jr.",
    article_url="https://en.wikipedia.org/wiki/Pentag%C3%B3n_Jr.",
    revision_id=1393794346,
    ring_names=("Penta", "Pentagón Jr."),
    debut="2007",
    retired=None,
    lead_text="Pentagón Jr. is a Mexican professional wrestler.",
    lead_hash="h",
    summary_ko="펜타는 멕시코 선수다.",
    summary_model="m",
    fetched_at=datetime(2026, 12, 29, 3, 0, tzinfo=UTC),
)


class _Repo(WrestlerWikiProfileReadRepository):
    def __init__(self) -> None:
        self.asked: list[str] = []

    async def find(self, wrestler_name: str) -> WrestlerWikiProfile | None:
        self.asked.append(wrestler_name)
        return PROFILE if wrestler_name == "Penta" else None


@pytest.mark.asyncio
async def test_maps_entity_to_response() -> None:
    repo = _Repo()
    out = await WrestlerWikiProfileInteractor(repository=repo).get_profile(" Penta ")
    assert repo.asked == ["Penta"]
    assert out is not None
    assert out.name == "Penta"
    assert out.title == "Pentagón Jr."
    assert out.revision == 1393794346
    assert out.ring_names == ["Penta", "Pentagón Jr."]
    assert out.debut == "2007"
    assert out.retired is None
    assert out.summary_ko == "펜타는 멕시코 선수다."
    assert out.fetched_at == "2026-12-29T03:00:00+00:00"


@pytest.mark.asyncio
async def test_missing_is_none() -> None:
    assert (
        await WrestlerWikiProfileInteractor(repository=_Repo()).get_profile("X") is None
    )
