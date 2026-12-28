"""Wikimedia Pageviews REST — 문서 하나의 일별 사람 조회수.

    GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/
        en.wikipedia/all-access/user/{문서}/daily/{YYYYMMDD}/{YYYYMMDD}

- `user`만 센다(봇·크롤러 제외).
- **문서 이름은 정규 제목이어야 한다.** 리다이렉트 이름(`IYO_SKY`)으로 물으면 그
  리다이렉트 문서 자체의 조회수(하루 0~3회)가 나온다 — 2026-12-28 실측. 정규화는
  부르는 쪽이 `WikiTitlePort`로 먼저 한다.
- 그 기간에 데이터가 아예 없으면 404다 — 빈 결과로 돌려준다(실패가 아니다).
"""

from __future__ import annotations

import logging
from datetime import date, datetime
from urllib.parse import quote

import httpx

from kayfabe.app.ports.output.pageview_port import PageviewPort

logger = logging.getLogger(__name__)

_BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user"
#: 다른 위키 어댑터(`ontology/adapter/outbound/wikipedia_*`)와 같은 이름을 쓴다.
_USER_AGENT = "jsangho-ontology-crawler/1.0 (https://jsangho.cloud)"
_TIMEOUT = httpx.Timeout(20.0)


class WikimediaPageviewCollector(PageviewPort):
    def __init__(self, *, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport

    async def daily(
        self, article: str, start: date, end: date
    ) -> dict[date, int] | None:
        path = quote(article.replace(" ", "_"), safe="")
        url = f"{_BASE}/{path}/daily/{start:%Y%m%d}/{end:%Y%m%d}"
        try:
            async with httpx.AsyncClient(
                transport=self._transport, timeout=_TIMEOUT, follow_redirects=True
            ) as client:
                response = await client.get(url, headers={"User-Agent": _USER_AGENT})
        except httpx.HTTPError:
            logger.warning(
                "[kayfabe.pageviews] 요청 실패 | article=%s", article, exc_info=True
            )
            return None
        if response.status_code == 404:
            return {}
        if response.status_code != 200:
            logger.warning(
                "[kayfabe.pageviews] 응답 %d | article=%s",
                response.status_code,
                article,
            )
            return None
        found: dict[date, int] = {}
        for item in response.json().get("items", []):
            day = datetime.strptime(str(item["timestamp"])[:8], "%Y%m%d").date()
            found[day] = int(item["views"])
        return found
