"""Wikimedia 조회수 수집기 — 200은 날짜별 값, 404는 빈 값, 그 밖은 `None`."""

from __future__ import annotations

from datetime import date

import httpx
import pytest

from kayfabe.adapter.outbound.collectors.wikimedia_pageview_collector import (
    WikimediaPageviewCollector,
)


def _collector(status: int, body: dict | None = None, seen: list[str] | None = None):
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(str(request.url))
        return httpx.Response(status, json=body or {})

    return WikimediaPageviewCollector(transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_reads_daily_views_and_encodes_title() -> None:
    seen: list[str] = []
    body = {
        "items": [
            {"timestamp": "2026122100", "views": 1278},
            {"timestamp": "2026122200", "views": 4048},
        ]
    }
    views = await _collector(200, body, seen).daily(
        "Iyo Sky", date(2026, 12, 21), date(2026, 12, 22)
    )
    assert views == {date(2026, 12, 21): 1278, date(2026, 12, 22): 4048}
    assert "/Iyo_Sky/daily/20261221/20261222" in seen[0]


@pytest.mark.asyncio
async def test_no_data_is_empty_not_failure() -> None:
    assert await _collector(404).daily("X", date(2026, 1, 1), date(2026, 1, 2)) == {}


@pytest.mark.asyncio
async def test_server_error_is_none() -> None:
    assert await _collector(500).daily("X", date(2026, 1, 1), date(2026, 1, 2)) is None
