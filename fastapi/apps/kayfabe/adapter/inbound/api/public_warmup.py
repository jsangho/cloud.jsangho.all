"""기동 직후 워밍업 — 재기동 뒤 첫 방문자가 찬 서버를 만나지 않게 한다.

재기동하면 DB 연결 풀이 비어 있다. 첫 요청들이 Supabase까지 TCP·TLS·인증을 새로
맺고, SQLAlchemy가 쿼리를 처음 준비하는 비용까지 떠안는다(2026-12-28 운영 실측:
AI 성적 첫 요청 474ms, 데워진 뒤 미스 110ms). 그래서 기동할 때 두 가지를 한다.

1. 연결 몇 개를 **동시에** 열어 풀에 남긴다.
2. 공개 읽기 API를 앱 안에서 한 번씩 불러 쿼리를 데우고 응답 캐시도 채운다.

**워밍업은 기동을 막지 않는다.** 실패해도 로그만 남기고, 상한 시간을 넘기면 그만둔다
— 워밍업 때문에 서버가 안 뜨는 것이 첫 요청이 느린 것보다 훨씬 나쁘다.
"""

from __future__ import annotations

import asyncio
import logging
import time

import httpx
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine
from starlette.types import ASGIApp

logger = logging.getLogger(__name__)

#: 홈·데이터 센터가 처음 부르는 공개 읽기. 전부 `public_cache` 화이트리스트 안이다.
WARMUP_PATHS: tuple[str, ...] = (
    "/api/ple_events/events",
    "/api/ple_events/ai-stats",
    "/api/ple_events/results",
    "/api/data-center/overview",
    "/api/title-acquisitions/",
)
#: 홈 한 화면이 동시에 쏘는 요청 수 정도. 풀 크기(5)를 넘기지 않는다.
WARM_CONNECTIONS = 3
TIMEOUT_SECONDS = 10.0


async def warm_up(app: ASGIApp, engine: AsyncEngine | None) -> None:
    """연결 풀과 공개 읽기를 데운다. 어떤 경우에도 예외를 밖으로 내지 않는다."""
    if engine is None:
        # 더미 모드(로컬 `.env`의 DB URL이 빈 값) — 데울 DB가 없고 공개 API는 503이다.
        return
    started = time.perf_counter()
    try:
        await asyncio.wait_for(_run(app, engine), timeout=TIMEOUT_SECONDS)
    except Exception:  # noqa: BLE001 — 워밍업 실패가 기동 실패가 되면 안 된다
        logger.warning("[warmup] 실패 — 기동은 계속한다", exc_info=True)
        return
    logger.info("[warmup] 완료 %.0fms", (time.perf_counter() - started) * 1000)


async def _run(app: ASGIApp, engine: AsyncEngine) -> None:
    await asyncio.gather(*(_open_connection(engine) for _ in range(WARM_CONNECTIONS)))
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://warmup"
    ) as client:
        responses = await asyncio.gather(*(client.get(path) for path in WARMUP_PATHS))
    for path, response in zip(WARMUP_PATHS, responses, strict=True):
        if response.status_code != 200:
            logger.warning("[warmup] %s -> %d", path, response.status_code)


async def _open_connection(engine: AsyncEngine) -> None:
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
