"""레슬링 매체 RSS에서 헤드라인을 받는다 — 제목·링크·발행 시각 (+ 본문은 잠깐).

본문(RSS `description`·`content:encoded`·Atom `summary`·`content`)은 `Headline.summary`
에 **잠깐만** 싣는다 — 수집 스크립트가 거기서 명부 이름을 뽑고 버린다. 표에는 본문 칸이
없다(2026-12-28 · 제목이 이름을 감춘 가면 선수 기사를 급상승 근거로 잇기 위해).

## 매체를 고른 기준 (2026-12-28 실측)

예측 코퍼스가 이미 허용한 보도 매체(`prediction_knowledge_sources.REPORTING_DOMAINS`
와 종합 매체 목록) 중 **피드가 실제로 열리는 곳**만 넣었다. 새 도메인은 넣지 않는다.
robots.txt는 여섯 곳 모두 피드 경로를 막지 않는다. `pwinsider.com`은 피드가 404라 뺐다.

**구글 뉴스 RSS는 쓰지 않는다** — `news.google.com/robots.txt`가 `Disallow: /`이고
`/rss`를 허용하지 않는다. 사람이 누르는 링크와 서버가 긁는 것은 다르다.

피드는 매체당 최근 20~40건(이틀~닷새치)뿐이라 **자주 받아 쌓아야** 한 주가 찬다 —
서버 크론이 여섯 시간마다 돈다.
"""

from __future__ import annotations

import html
import logging
import re
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

import httpx

from kayfabe.domain.services.riser_reasons import Headline

logger = logging.getLogger("uvicorn.error")

FEEDS: tuple[str, ...] = (
    "https://www.fightful.com/rss.xml",
    "https://www.postwrestling.com/feed/",
    "https://www.pwtorch.com/site/feed/",
    "https://www.wrestlinginc.com/feed/",
    "https://www.wrestlingheadlines.com/feed/",
    "https://wrestletalk.com/feed/",
)

_USER_AGENT = "jsangho-ontology-crawler/1.0 (https://jsangho.cloud)"
_TIMEOUT = httpx.Timeout(20.0)
#: 피드 하나가 이보다 크면 읽지 않는다 — 비정상 응답을 파서에 넣지 않는다.
_MAX_BYTES = 3 * 1024 * 1024
_ATOM = "{http://www.w3.org/2005/Atom}"
_CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
#: 본문은 이름만 찾고 버린다 — 이보다 길면 자른다(전문을 싣는 매체가 있다).
_SUMMARY_MAX = 20_000
_TAG = re.compile(r"<[^>]+>")


def _plain(markup: str | None) -> str | None:
    """HTML 조각 → 글자만. 이름 찾기에만 쓰니 서식은 버려도 된다."""
    if not markup:
        return None
    text = html.unescape(_TAG.sub(" ", markup))
    text = " ".join(text.split())
    return text[:_SUMMARY_MAX] or None


def _parse_time(text: str | None) -> datetime | None:
    if not text:
        return None
    text = text.strip()
    try:
        parsed = parsedate_to_datetime(text)  # RSS: RFC 822
    except (TypeError, ValueError):
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))  # Atom
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def parse_feed(xml_bytes: bytes, *, fallback_source: str) -> list[Headline]:
    """RSS 2.0과 Atom 둘 다. 제목·링크·시각 중 하나라도 없으면 그 항목은 버린다."""
    if b"<!DOCTYPE" in xml_bytes[:2000] or b"<!ENTITY" in xml_bytes:
        return []  # 엔티티 선언이 있는 피드는 읽지 않는다(확장 공격 방지).
    root = ET.fromstring(xml_bytes)
    items: list[Headline] = []
    for node in root.iter("item"):
        title = html.unescape(node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        published = _parse_time(node.findtext("pubDate"))
        summary = _plain(
            " ".join(
                t for t in (node.findtext("description"), node.findtext(_CONTENT)) if t
            )
        )
        if title and link.startswith("http") and published:
            items.append(
                Headline(
                    urlparse(link).netloc or fallback_source,
                    title,
                    link,
                    published,
                    summary=summary,
                )
            )
    for node in root.iter(f"{_ATOM}entry"):
        title = html.unescape(node.findtext(f"{_ATOM}title") or "").strip()
        link_node = node.find(f"{_ATOM}link")
        link = (link_node.get("href") if link_node is not None else "") or ""
        published = _parse_time(
            node.findtext(f"{_ATOM}published") or node.findtext(f"{_ATOM}updated")
        )
        summary = _plain(
            " ".join(
                t
                for t in (
                    node.findtext(f"{_ATOM}summary"),
                    node.findtext(f"{_ATOM}content"),
                )
                if t
            )
        )
        if title and link.startswith("http") and published:
            items.append(
                Headline(
                    urlparse(link).netloc or fallback_source,
                    title,
                    link,
                    published,
                    summary=summary,
                )
            )
    return items


class HeadlineFeedCollector:
    def __init__(self, *, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport

    async def fetch_all(self) -> tuple[list[Headline], list[str]]:
        """모든 피드의 헤드라인과, 실패한 피드 주소 목록. 한 곳이 죽어도 나머지는 받는다."""
        headlines: list[Headline] = []
        failed: list[str] = []
        async with httpx.AsyncClient(
            transport=self._transport,
            timeout=_TIMEOUT,
            follow_redirects=True,
            headers={"User-Agent": _USER_AGENT},
        ) as client:
            for url in FEEDS:
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                    if len(response.content) > _MAX_BYTES:
                        raise ValueError("feed too large")
                    headlines.extend(
                        parse_feed(
                            response.content, fallback_source=urlparse(url).netloc
                        )
                    )
                except (httpx.HTTPError, ET.ParseError, ValueError) as exc:
                    logger.warning("[HeadlineFeedCollector] %s 실패 | %s", url, exc)
                    failed.append(url)
        return headlines, failed
