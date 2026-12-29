"""기사 원문 읽기 어댑터 — 허브의 robots 판정·페이지 가져오기를 쓰고 본문만 뽑는다.

관문 셋.
1. **허용 매체** — 헤드라인을 모으는 여섯 매체(`headline_feed_collector.FEEDS`)의 호스트만.
   주소는 이미 헤드라인 표에서 온 것이지만, 표가 오염돼도 다른 호스트로 요청이 나가지 않게
   한 번 더 막는다.
2. **robots.txt** — 막힌 경로는 가져오지 않는다. 판정을 못 하면 가져가지 않는다(허브 정책).
3. **본문만** — 메뉴·관련 기사·광고를 걷어 내고 문단 글자만 남긴다.

본문을 고르는 순서 (2026-12-29 여섯 매체 실측):
- `.entry-content`(워드프레스) — wrestlingheadlines는 `<article>` 이 사이드바 카드라
  가장 큰 `<article>` 도 90자뿐이었다. 본문은 여기 있다.
- 글자가 가장 많은 `<article>` — pwtorch·wrestlinginc·postwrestling·wrestletalk·fightful.
- 둘 다 짧으면 `<main>` → `<body>`.

허브의 `PublicSourceUseCase` 를 쓰지 않은 이유: 그쪽은 `<body>` 전체를 한 줄로 펴서
메뉴·티커가 앞을 채운다(pwtorch 18,920자 중 앞부분이 뉴스 티커). 요약은 앞부분만 모델에
넣으므로 본문을 정확히 집는 게 중요하다. 허브의 그 동작은 예측 코퍼스가 쓰고 있어 바꾸지
않았다.
"""

from __future__ import annotations

import logging
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag

from kayfabe.app.ports.output.headline_article_reader import HeadlineArticleReader
from ontology.app.ports.output.robots_policy_port import RobotsPolicyPort
from ontology.app.ports.output.web_page_fetcher_port import WebPageFetcherPort

logger = logging.getLogger("uvicorn.error")

_NOISE_TAGS = (
    "script",
    "style",
    "nav",
    "header",
    "footer",
    "aside",
    "form",
    "noscript",
    "figure",
    "iframe",
    "svg",
    "button",
)
_TEXT_TAGS = ("p", "h2", "h3", "h4", "li", "blockquote")
#: 이보다 짧은 후보는 본문이 아니라 카드·요약으로 본다.
_MIN_BODY_CHARS = 800


def feed_hosts(feed_urls: tuple[str, ...]) -> frozenset[str]:
    """피드 주소 → 기사 링크가 올 수 있는 호스트(`www.` 붙은 쪽·뗀 쪽 둘 다).

    실측: wrestlingheadlines는 피드가 `www.` 인데 기사 링크는 `www.` 가 없다.
    """
    hosts: set[str] = set()
    for url in feed_urls:
        host = urlparse(url).netloc.lower()
        bare = host.removeprefix("www.")
        hosts.update({bare, f"www.{bare}"})
    return frozenset(hosts)


def _text_of(node: Tag) -> str:
    parts = [el.get_text(" ", strip=True) for el in node.find_all(_TEXT_TAGS)]
    # `li` 안의 `p` 처럼 겹친 요소가 같은 글을 두 번 내는 것을 막는다.
    lines: list[str] = []
    for part in parts:
        if part and (not lines or part != lines[-1]):
            lines.append(part)
    return "\n".join(lines)


def extract_article_text(html: str) -> str:
    """HTML → 본문 문단 글자(줄바꿈으로 구분). 못 찾으면 빈 문자열."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(_NOISE_TAGS):
        tag.decompose()

    entry = soup.select_one(".entry-content")
    if entry is not None:
        text = _text_of(entry)
        if len(text) >= _MIN_BODY_CHARS:
            return text

    articles = [_text_of(a) for a in soup.find_all("article")]
    best = max(articles, key=len, default="")
    if len(best) >= _MIN_BODY_CHARS:
        return best

    fallback = soup.find("main") or soup.body or soup
    return _text_of(fallback) if isinstance(fallback, Tag) else best


class WebHeadlineArticleReader(HeadlineArticleReader):
    def __init__(
        self,
        *,
        allowed_hosts: frozenset[str],
        robots: RobotsPolicyPort,
        fetcher: WebPageFetcherPort,
    ) -> None:
        self._allowed_hosts = frozenset(h.lower() for h in allowed_hosts)
        self._robots = robots
        self._fetcher = fetcher

    async def read(self, url: str) -> str | None:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or (
            parsed.netloc.lower() not in self._allowed_hosts
        ):
            logger.warning("[WebHeadlineArticleReader] 허용 매체 밖 | url=%s", url)
            return None
        try:
            if not await self._robots.is_allowed(url):
                logger.info(
                    "[WebHeadlineArticleReader] robots.txt가 막음 | url=%s", url
                )
                return None
            page = await self._fetcher.fetch(url)
        except Exception as exc:  # noqa: BLE001 — 네트워크 실패는 "못 읽음"으로 답한다
            logger.warning(
                "[WebHeadlineArticleReader] 가져오기 실패 | url=%s | %r", url, exc
            )
            return None
        if page.status_code != 200:
            logger.info(
                "[WebHeadlineArticleReader] 응답 %s | url=%s", page.status_code, url
            )
            return None
        return extract_article_text(page.html) or None
