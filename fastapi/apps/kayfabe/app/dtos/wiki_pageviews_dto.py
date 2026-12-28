"""선수 위키 조회수 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PageviewPointResponse:
    #: ISO 날짜(UTC 기준 하루 — 위키미디어가 그렇게 센다).
    day: str
    views: int


@dataclass(frozen=True)
class WrestlerPageviewsResponse:
    wrestler_name: str
    #: 창의 양 끝(ISO). 끝은 표 전체의 마지막 날이다.
    start: str
    end: str
    points: list[PageviewPointResponse]
    #: 끝 날을 포함한 최근 7일 합계와, 그중 값이 있던 날 수(분모).
    week_total: int
    week_days: int


@dataclass(frozen=True)
class RiserTagResponse:
    #: `title_won` · `title_lost` · `ple_win` · `ple_match`
    kind: str
    label: str
    on: str


@dataclass(frozen=True)
class RiserHeadlineResponse:
    source: str
    title: str
    url: str
    published_at: str
    #: 기계 번역 — 없으면 화면이 원문을 낸다.
    title_ko: str | None = None
    #: `weekly` · `ple` · `news`
    category: str | None = None
    show: str | None = None
    #: 이름을 찾은 곳 — `title` · `body`(본문에서만 언급, 화면이 따로 표시한다).
    matched_in: str = "title"


@dataclass(frozen=True)
class HeadlinePageResponse:
    items: list[RiserHeadlineResponse]
    #: 조건에 맞는 전체 수 — 「더 보기」의 분모.
    total: int


@dataclass(frozen=True)
class PageviewRiserResponse:
    wrestler_name: str
    current_views: int
    previous_views: int
    ratio: float
    #: 그 주에 DB에 남은 일 — 없으면 빈 목록이다(지어내지 않는다).
    tags: list[RiserTagResponse] = field(default_factory=list)
    #: 그 주 허용 매체 헤드라인 중 제목에 이름이 있는 것(최신순, 최대 셋).
    headlines: list[RiserHeadlineResponse] = field(default_factory=list)
    #: 조회수를 센 영어 위키백과 문서 제목 — 화면이 선수 사진을 찾는 열쇠.
    article_title: str | None = None


@dataclass(frozen=True)
class PageviewRisersResponse:
    #: 표가 비었으면 네 날짜 모두 `None`이고 `risers`는 빈 목록이다.
    current_start: str | None
    current_end: str | None
    previous_start: str | None
    previous_end: str | None
    #: 지난주 합계가 이 값 아래면 순위에 넣지 않는다.
    min_baseline: int
    #: 비교 대상이 된 선수 수 — 순위의 분모.
    compared: int
    risers: list[PageviewRiserResponse]
