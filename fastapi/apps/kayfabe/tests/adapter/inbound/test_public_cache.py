"""공개 읽기 API 캐시 정책 테스트.

지키는 계약은 하나다: **사용자별 응답에는 절대 붙지 않는다.** 붙는 쪽이 빠지면
느릴 뿐이지만, 붙지 말아야 할 쪽에 붙으면 공유 캐시가 남의 픽을 내준다.
"""

from __future__ import annotations

import pytest

from kayfabe.adapter.inbound.api.public_cache import (
    PUBLIC_CACHE_CONTROL,
    cache_control_for,
)


@pytest.mark.parametrize(
    "path",
    [
        "/api/ple_events/events",
        "/api/ple_events/ai-stats",
        "/api/ple_events/results",
        "/api/ple_events/wrestlepalooza/ai-predictions",
        "/api/data-center/overview",
        "/api/data-center/birthdays",
        "/api/data-center/championships/WWE Intercontinental Championship",
        "/api/data-center/championships/WWE Intercontinental Championship/reigns",
        "/api/data-center/wrestlers/Roman Reigns/pageviews",
        "/api/data-center/pageviews/risers",
        "/api/data-center/headlines",
        "/api/ple-matches/competitors",
        "/api/ple-matches/competitors/Roman Reigns",
        "/api/title-acquisitions/",
    ],
)
def test_public_reads_are_cacheable(path: str) -> None:
    assert cache_control_for("GET", path, 200) == PUBLIC_CACHE_CONTROL


@pytest.mark.parametrize(
    "path",
    [
        # 보드는 client_id·user_id로 내 픽을 싣는다.
        "/api/ple_events/wrestlepalooza",
        "/api/ple_events/wrestlepalooza/live",
        # 랭킹은 nickname으로 내 순위를 싣는다.
        "/api/ple-match-picks/",
        "/api/ple_events/myself",
        "/api/me",
        "/api/sandbox/careers/1",
        "/api/shop/items",
    ],
)
def test_user_specific_reads_are_not_cached(path: str) -> None:
    assert cache_control_for("GET", path, 200) is None


def test_writes_are_not_cached() -> None:
    assert cache_control_for("POST", "/api/ple_events/x/ai-predictions", 200) is None


def test_failures_are_not_cached() -> None:
    # DB가 잠깐 끊긴 503이 공유 캐시에 1분 남으면 안 된다.
    assert cache_control_for("GET", "/api/ple_events/events", 503) is None
