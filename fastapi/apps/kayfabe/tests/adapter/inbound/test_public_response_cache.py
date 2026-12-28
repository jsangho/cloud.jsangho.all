"""서버 쪽 공개 응답 캐시 테스트.

지키는 계약 넷.

1. 화이트리스트 GET만 재사용한다 — 사용자별 응답(대회 보드·랭킹)은 매번 새로 만든다.
2. CORS 헤더는 **요청마다** 맞게 붙는다 — 캐시가 첫 요청자의 도메인을 저장하면 안 된다.
3. 쓰기가 성공하면 비운다 — 실패한 쓰기는 비우지 않는다.
4. 200이 아닌 응답과 만료된 항목은 다시 쓰지 않는다.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

from kayfabe.adapter.inbound.api import public_response_cache as cache_module
from kayfabe.adapter.inbound.api.public_response_cache import PublicResponseCache

ORIGIN_A = "https://kayfabe.jsangho.cloud"
ORIGIN_B = "https://jsangho.cloud"


class _Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def _build() -> tuple[TestClient, dict[str, int], _Clock]:
    calls: dict[str, int] = {}
    clock = _Clock()
    app = FastAPI()

    def hit(name: str) -> int:
        calls[name] = calls.get(name, 0) + 1
        return calls[name]

    @app.get("/api/ple_events/events")
    def events() -> dict[str, int]:
        return {"n": hit("events")}

    @app.get("/api/ple_events/{slug}")
    def board(slug: str) -> dict[str, int]:
        return {"n": hit("board")}

    @app.get("/api/data-center/overview")
    def overview() -> dict[str, int]:
        n = hit("overview")
        if n == 1:
            raise HTTPException(status_code=503, detail="db down")
        return {"n": n}

    @app.post("/api/ple_events/{slug}/ai-predictions")
    def generate(slug: str, fail: bool = False) -> dict[str, bool]:
        if fail:
            raise HTTPException(status_code=422, detail="bad")
        return {"ok": True}

    # main.py와 같은 순서: 캐시를 먼저 등록해 CORS 안쪽에 둔다.
    app.add_middleware(PublicResponseCache, clock=clock)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[ORIGIN_A, ORIGIN_B],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return TestClient(app), calls, clock


def test_public_get_is_served_from_cache_within_ttl() -> None:
    client, calls, _ = _build()
    first = client.get("/api/ple_events/events")
    second = client.get("/api/ple_events/events")
    assert first.json() == second.json() == {"n": 1}
    assert calls["events"] == 1
    assert first.headers["x-app-cache"] == "miss"
    assert second.headers["x-app-cache"] == "hit"


def test_per_user_route_is_never_cached() -> None:
    client, calls, _ = _build()
    client.get("/api/ple_events/wrestlepalooza")
    client.get("/api/ple_events/wrestlepalooza")
    assert calls["board"] == 2


def test_cors_origin_is_per_request_not_cached() -> None:
    client, _, _ = _build()
    a = client.get("/api/ple_events/events", headers={"Origin": ORIGIN_A})
    b = client.get("/api/ple_events/events", headers={"Origin": ORIGIN_B})
    assert b.headers["x-app-cache"] == "hit"
    assert a.headers["access-control-allow-origin"] == ORIGIN_A
    assert b.headers["access-control-allow-origin"] == ORIGIN_B


def test_entry_expires_after_ttl() -> None:
    client, calls, clock = _build()
    client.get("/api/ple_events/events")
    clock.now += cache_module.TTL_SECONDS + 0.1
    assert client.get("/api/ple_events/events").json() == {"n": 2}
    assert calls["events"] == 2


def test_failed_response_is_not_cached() -> None:
    client, calls, _ = _build()
    assert client.get("/api/data-center/overview").status_code == 503
    assert client.get("/api/data-center/overview").json() == {"n": 2}
    assert client.get("/api/data-center/overview").json() == {"n": 2}
    assert calls["overview"] == 2


def test_successful_write_clears_cache() -> None:
    client, calls, _ = _build()
    client.get("/api/ple_events/events")
    client.post("/api/ple_events/wrestlepalooza/ai-predictions")
    client.get("/api/ple_events/events")
    assert calls["events"] == 2


def test_failed_write_keeps_cache() -> None:
    client, calls, _ = _build()
    client.get("/api/ple_events/events")
    client.post("/api/ple_events/wrestlepalooza/ai-predictions?fail=true")
    client.get("/api/ple_events/events")
    assert calls["events"] == 1


def test_query_string_is_part_of_the_key() -> None:
    client, calls, _ = _build()
    client.get("/api/ple_events/events?brand=raw")
    client.get("/api/ple_events/events?brand=nxt")
    assert calls["events"] == 2
