"""대회 위키 첫머리 엔드포인트 — 경로·camelCase 응답·404."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from kayfabe.adapter.inbound.api.v1.event_wiki_profile_router import (
    event_wiki_profile_router,
)
from kayfabe.app.dtos.event_wiki_profile_dto import EventWikiProfileResponse
from kayfabe.dependencies.event_wiki_profile_provider import (
    get_event_wiki_profile_use_case,
)


class _UseCase:
    async def get_profile(self, event_slug: str) -> EventWikiProfileResponse | None:
        if event_slug != "wrestlemania":
            return None
        return EventWikiProfileResponse(
            slug="wrestlemania",
            title="WrestleMania 42",
            url="https://en.wikipedia.org/wiki/WrestleMania_42",
            revision=1393752454,
            summary_ko=None,
            fetched_at="2026-12-29T03:00:00+00:00",
        )


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(event_wiki_profile_router, prefix="/api")
    app.dependency_overrides[get_event_wiki_profile_use_case] = lambda: _UseCase()
    return TestClient(app)


def test_ok_shape_is_camel_case() -> None:
    res = _client().get("/api/data-center/events/wrestlemania/wiki")
    assert res.status_code == 200
    assert res.json() == {
        "slug": "wrestlemania",
        "title": "WrestleMania 42",
        "url": "https://en.wikipedia.org/wiki/WrestleMania_42",
        "revision": 1393752454,
        "summaryKo": None,
        "fetchedAt": "2026-12-29T03:00:00+00:00",
    }


def test_missing_is_404() -> None:
    assert _client().get("/api/data-center/events/bad-blood/wiki").status_code == 404
