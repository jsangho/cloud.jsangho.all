"""기동 워밍업 테스트.

지키는 계약 셋.

1. 공개 읽기를 한 번씩 불러 **응답 캐시를 채운다** — 다음 요청이 `hit`이다.
2. 무엇이 실패해도 **예외를 내지 않는다** — 워밍업이 기동을 막으면 안 된다.
3. 더미 모드(엔진 없음)에서는 아무것도 하지 않는다.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from kayfabe.adapter.inbound.api import public_warmup
from kayfabe.adapter.inbound.api.public_response_cache import PublicResponseCache


class _FakeEngine:
    def __init__(self, *, fail: bool = False) -> None:
        self.opened = 0
        self._fail = fail

    @asynccontextmanager
    async def connect(self):  # noqa: ANN201
        if self._fail:
            raise ConnectionError("db down")
        self.opened += 1
        yield self

    async def execute(self, _statement: Any) -> None:
        return None


def _app() -> tuple[FastAPI, dict[str, int]]:
    calls: dict[str, int] = {}
    app = FastAPI()
    for path in public_warmup.WARMUP_PATHS:

        def handler(path: str = path) -> dict[str, str]:
            calls[path] = calls.get(path, 0) + 1
            return {"path": path}

        app.add_api_route(path, handler, methods=["GET"])
    app.add_middleware(PublicResponseCache)
    return app, calls


async def _start_stack(app: FastAPI) -> Any:
    # Starlette는 첫 호출에서 미들웨어 스택을 만든다. 운영에서는 lifespan 호출이
    # 그 첫 호출이라 워밍업과 실제 요청이 **같은 캐시 인스턴스**를 쓴다.
    if app.middleware_stack is None:
        app.middleware_stack = app.build_middleware_stack()
    return app


@pytest.mark.asyncio
async def test_warm_up_fills_the_response_cache() -> None:
    app, calls = _app()
    await _start_stack(app)
    engine = _FakeEngine()
    await public_warmup.warm_up(app, engine)  # type: ignore[arg-type]

    assert engine.opened == public_warmup.WARM_CONNECTIONS
    assert all(calls[p] == 1 for p in public_warmup.WARMUP_PATHS)
    with TestClient(app) as client:
        response = client.get(public_warmup.WARMUP_PATHS[0])
    assert response.headers["x-app-cache"] == "hit"
    assert calls[public_warmup.WARMUP_PATHS[0]] == 1


@pytest.mark.asyncio
async def test_warm_up_swallows_failures() -> None:
    app, calls = _app()
    await public_warmup.warm_up(app, _FakeEngine(fail=True))  # type: ignore[arg-type]
    assert calls == {}


@pytest.mark.asyncio
async def test_warm_up_skips_in_dummy_mode() -> None:
    app, calls = _app()
    await public_warmup.warm_up(app, None)
    assert calls == {}
