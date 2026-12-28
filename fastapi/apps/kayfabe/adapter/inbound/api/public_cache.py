"""공개 읽기 API의 캐시 정책.

**누구에게나 같은 답을 주는 GET만** 캐시를 허락한다. 화이트리스트인 이유는 반대
방향의 실수가 훨씬 비싸서다 — 사용자별 응답(`/ple_events/{slug}`의 `myPick`,
랭킹의 `nickname`)이 공유 캐시에 실리면 남의 픽이 보인다. 빠진 경로는 느릴 뿐이다.

값은 짧게 잡았다. 결과 확정·예측 생성 뒤 화면이 늦게 따라오는 시간이 곧 이 값이다.
"""

from __future__ import annotations

import re

#: 브라우저 30초 · 공유 캐시 60초 · 만료 뒤 5분간은 낡은 값을 주며 뒤에서 갱신.
PUBLIC_CACHE_CONTROL = "public, max-age=30, s-maxage=60, stale-while-revalidate=300"

_PUBLIC_GET_PATHS = re.compile(
    r"^/api/(?:"
    r"ple_events/(?:events|ai-stats|results)"
    r"|ple_events/[a-z0-9-]+/ai-predictions"
    r"|data-center/.+"
    r"|ple-matches/competitors(?:/[^/]+)?"
    r"|title-acquisitions/(?:competitors/[^/]+)?"
    r")$"
)


def is_public_get(method: str, path: str) -> bool:
    """누구에게나 같은 답을 주는 GET인가 — 헤더와 서버 응답 캐시가 **같은 목록**을 쓴다."""
    return method == "GET" and _PUBLIC_GET_PATHS.match(path) is not None


def cache_control_for(method: str, path: str, status_code: int) -> str | None:
    """붙일 `Cache-Control` 값. 붙이지 않을 응답이면 `None`.

    `path`는 Starlette의 `request.url.path` — **이미 디코딩된** 경로다(벨트 이름의
    공백이 `%20`이 아니라 공백으로 온다).

    실패 응답은 캐시하지 않는다 — DB가 잠깐 끊긴 503이 1분 동안 남으면 안 된다.
    """
    if status_code != 200 or not is_public_get(method, path):
        return None
    return PUBLIC_CACHE_CONTROL
