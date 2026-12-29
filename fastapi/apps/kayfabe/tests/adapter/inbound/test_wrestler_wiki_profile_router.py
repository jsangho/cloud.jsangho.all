"""선수 위키 프로필 엔드포인트 — 경로·camelCase 응답·404."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from kayfabe.adapter.inbound.api.v1.wrestler_wiki_profile_router import (
    wrestler_wiki_profile_router,
)
from kayfabe.app.dtos.wrestler_wiki_profile_dto import WrestlerWikiProfileResponse
from kayfabe.dependencies.wrestler_wiki_profile_provider import (
    get_wrestler_wiki_profile_use_case,
)


class _UseCase:
    async def get_profile(
        self, wrestler_name: str
    ) -> WrestlerWikiProfileResponse | None:
        if wrestler_name != "IYO SKY":
            return None
        return WrestlerWikiProfileResponse(
            name="IYO SKY",
            title="Iyo Sky",
            url="https://en.wikipedia.org/wiki/Iyo_Sky",
            revision=1393104257,
            ring_names=["Io Shirai", "Iyo Sky"],
            debut="March 4, 2007",
            retired=None,
            summary_ko=None,
            fetched_at="2026-12-29T03:00:00+00:00",
        )


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(wrestler_wiki_profile_router, prefix="/api")
    app.dependency_overrides[get_wrestler_wiki_profile_use_case] = lambda: _UseCase()
    return TestClient(app)


def test_ok_shape_is_camel_case() -> None:
    res = _client().get("/api/data-center/wrestlers/IYO SKY/wiki")
    assert res.status_code == 200
    assert res.json() == {
        "name": "IYO SKY",
        "title": "Iyo Sky",
        "url": "https://en.wikipedia.org/wiki/Iyo_Sky",
        "revision": 1393104257,
        "ringNames": ["Io Shirai", "Iyo Sky"],
        "debut": "March 4, 2007",
        "retired": None,
        "summaryKo": None,
        "fetchedAt": "2026-12-29T03:00:00+00:00",
    }


def test_missing_is_404() -> None:
    assert _client().get("/api/data-center/wrestlers/Nobody/wiki").status_code == 404
