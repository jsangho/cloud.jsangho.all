"""선수 위키 조회수 응답 스키마."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class _Camel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class PageviewPointSchema(_Camel):
    day: str
    views: int


class WrestlerPageviewsSchema(_Camel):
    wrestler_name: str = Field(alias="wrestlerName")
    start: str
    end: str
    """표 전체의 마지막 날 — 오늘이 아니다(조회수는 하루 늦게 확정된다)."""
    points: list[PageviewPointSchema]
    """값이 있는 날만. 빈 날을 0으로 채우지 않는다."""
    week_total: int = Field(alias="weekTotal")
    week_days: int = Field(alias="weekDays")
    """`weekTotal`을 센 날 수 — 7보다 작으면 빠진 날이 있다."""


class RiserTagSchema(_Camel):
    kind: str
    """`title_won` · `title_lost` · `ple_win` · `ple_match`"""
    label: str
    on: str


class RiserHeadlineSchema(_Camel):
    source: str
    title: str
    """원문 제목(영어)."""
    url: str
    published_at: str = Field(alias="publishedAt")
    title_ko: str | None = Field(default=None, alias="titleKo")
    """기계 번역. 없으면 원문을 보여 준다."""
    category: str | None = None
    """`weekly`(위클리 리포트) · `ple`(PLE 리포트) · `news`"""
    show: str | None = None
    """위클리면 쇼 이름, PLE면 대회 이름."""
    matched_in: str = Field(default="title", alias="matchedIn")
    """`title` · `body` — 급상승 근거에서만 `body` 가 나온다(본문에서만 언급된 기사)."""


class HeadlinePageSchema(_Camel):
    items: list[RiserHeadlineSchema]
    total: int


class PageviewRiserSchema(_Camel):
    wrestler_name: str = Field(alias="wrestlerName")
    current_views: int = Field(alias="currentViews")
    previous_views: int = Field(alias="previousViews")
    ratio: float
    """`currentViews / previousViews` — 2.0이면 두 배."""
    tags: list[RiserTagSchema] = Field(default_factory=list)
    """그 주에 DB에 남은 일(타이틀 변동·PLE). 없으면 빈 목록."""
    headlines: list[RiserHeadlineSchema] = Field(default_factory=list)
    """그 주 허용 매체 헤드라인 중 제목에 이름이 있는 것 — 최신순 최대 셋."""
    article_title: str | None = Field(default=None, alias="articleTitle")
    """조회수를 센 영어 위키백과 문서 제목 — 화면이 선수 사진을 찾는 열쇠."""


class PageviewRisersSchema(_Camel):
    current_start: str | None = Field(default=None, alias="currentStart")
    current_end: str | None = Field(default=None, alias="currentEnd")
    previous_start: str | None = Field(default=None, alias="previousStart")
    previous_end: str | None = Field(default=None, alias="previousEnd")
    min_baseline: int = Field(alias="minBaseline")
    """지난주 합계가 이 값 아래인 선수는 순위에 넣지 않는다."""
    compared: int
    """비교 대상이 된 선수 수(두 주 모두 이레가 차고 기준 이상) — 순위의 분모."""
    risers: list[PageviewRiserSchema]
