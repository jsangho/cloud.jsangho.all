"""공개 읽기 API의 **서버 쪽** 응답 캐시 — 같은 답을 짧게 재사용한다.

`Cache-Control` 헤더는 같은 브라우저의 재요청만 줄인다. 첫 방문자는 매번 DB 왕복
(쿼리당 ~30ms, 응답당 120~290ms)을 기다린다. 결과는 대회가 끝날 때나 바뀌므로
**프로세스 메모리에 30초** 두면 그 시간이 모든 방문자에게서 사라진다.

지킬 것 셋.

1. **대상은 `public_cache.is_public_get` 한 목록이다.** 사용자별 응답(`myPick`,
   랭킹의 `nickname`)이 실리면 남의 픽이 보인다 — 헤더 정책과 같은 이유로 화이트리스트다.
2. **CORS보다 안쪽에 둔다.** `Access-Control-Allow-Origin`은 요청한 도메인을 되돌려
   주는 값이라, CORS 바깥에서 저장하면 첫 요청자의 도메인이 다른 도메인에 섞인다.
   `main.py`에서 CORS보다 **먼저** 등록하는 이유다(나중에 등록한 것이 바깥이 된다).
3. **쓰기가 성공하면 통째로 비운다.** 관리자가 예측을 만들거나 결과를 확정하면 바로
   보여야 한다. 컨테이너 안 스크립트(`docker compose exec ... python`)는 다른 프로세스라
   이 캐시를 못 비운다 — 그 경우 최대 TTL만큼 늦다.

uvicorn 워커가 하나라서(compose `command`) 캐시도 하나다. 워커를 늘리면 비우기가
그 워커에만 닿는다 — 그때는 TTL만큼 늦는 것을 받아들이거나 공유 저장소로 옮긴다.
"""

from __future__ import annotations

import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from kayfabe.adapter.inbound.api.public_cache import is_public_get

TTL_SECONDS = 30.0
#: 경로에 선수 이름이 들어가는 항목이 있어 키가 무한히 늘 수 있다 — 오래된 것부터 버린다.
MAX_ENTRIES = 256
#: 큰 응답은 메모리를 아끼려고 싣지 않는다(지금 가장 큰 공개 응답도 이보다 한참 작다).
MAX_BODY_BYTES = 2 * 1024 * 1024

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
CACHE_STATUS_HEADER = b"x-app-cache"


@dataclass(frozen=True)
class _Entry:
    expires_at: float
    headers: list[tuple[bytes, bytes]]
    body: bytes


class PublicResponseCache:
    """순수 ASGI 미들웨어. 응답을 버퍼링하는 것은 캐시 대상 GET뿐이다."""

    def __init__(
        self, app: ASGIApp, *, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.app = app
        self._clock = clock
        self._entries: OrderedDict[str, _Entry] = OrderedDict()

    def clear(self) -> None:
        self._entries.clear()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method: str = scope["method"]
        if method not in _SAFE_METHODS:
            await self._call_and_clear_on_success(scope, receive, send)
            return
        if not is_public_get(method, scope["path"]):
            await self.app(scope, receive, send)
            return

        key = scope["path"] + "?" + scope.get("query_string", b"").decode("latin-1")
        entry = self._entries.get(key)
        if entry is not None and entry.expires_at > self._clock():
            self._entries.move_to_end(key)
            await _replay(entry, send)
            return
        await self._call_and_store(key, scope, receive, send)

    async def _call_and_clear_on_success(
        self, scope: Scope, receive: Receive, send: Send
    ) -> None:
        async def watch(message: Message) -> None:
            if message["type"] == "http.response.start" and message["status"] < 400:
                self.clear()
            await send(message)

        await self.app(scope, receive, watch)

    async def _call_and_store(
        self, key: str, scope: Scope, receive: Receive, send: Send
    ) -> None:
        start: Message | None = None
        chunks: list[bytes] = []
        size = 0
        passthrough = False

        async def capture(message: Message) -> None:
            nonlocal start, size, passthrough
            if passthrough:
                await send(message)
                return
            if message["type"] == "http.response.start":
                start = message
                if message["status"] != 200:
                    passthrough = True
                    await send(_with_status(message, b"bypass"))
                return
            if message["type"] == "http.response.body":
                body = message.get("body", b"")
                chunks.append(body)
                size += len(body)
                if size > MAX_BODY_BYTES:
                    # 너무 크다 — 지금까지 모은 것을 흘려보내고 저장은 포기한다.
                    passthrough = True
                    assert start is not None
                    await send(_with_status(start, b"bypass"))
                    await send(
                        {
                            "type": "http.response.body",
                            "body": b"".join(chunks),
                            "more_body": message.get("more_body", False),
                        }
                    )
                    return
                if not message.get("more_body", False):
                    assert start is not None
                    whole = b"".join(chunks)
                    self._store(key, start, whole)
                    await send(_with_status(start, b"miss"))
                    await send({"type": "http.response.body", "body": whole})
                return
            await send(message)

        await self.app(scope, receive, capture)

    def _store(self, key: str, start: Message, body: bytes) -> None:
        headers = [
            (k, v)
            for k, v in start.get("headers", [])
            if k.lower() != CACHE_STATUS_HEADER
        ]
        self._entries[key] = _Entry(
            expires_at=self._clock() + TTL_SECONDS,
            headers=headers,
            body=body,
        )
        self._entries.move_to_end(key)
        while len(self._entries) > MAX_ENTRIES:
            self._entries.popitem(last=False)


def _with_status(start: Message, status: bytes) -> Message:
    headers = [
        (k, v) for k, v in start.get("headers", []) if k.lower() != CACHE_STATUS_HEADER
    ]
    return {**start, "headers": [*headers, (CACHE_STATUS_HEADER, status)]}


async def _replay(entry: _Entry, send: Send) -> None:
    await send(
        {
            "type": "http.response.start",
            "status": 200,
            "headers": [*entry.headers, (CACHE_STATUS_HEADER, b"hit")],
        }
    )
    await send({"type": "http.response.body", "body": entry.body})
