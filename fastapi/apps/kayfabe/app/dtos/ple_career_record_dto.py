"""역대 PLE 전적 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PleYearRecordResponse:
    year: int
    wins: int
    losses: int
    draws: int
    #: 승 / (승+패). 끝난 경기가 없으면 `None`.
    win_rate: float | None


@dataclass(frozen=True)
class PleCareerRecordResponse:
    name: str
    #: 결과표에서 이 선수를 가린 위키 문서 제목.
    article_title: str
    total: PleYearRecordResponse
    #: 연도순. PLE에 나오지 않은 해는 없다(0승 0패 행을 만들지 않는다).
    years: list[PleYearRecordResponse]


@dataclass(frozen=True)
class PleLeaderRowResponse:
    name: str
    value: float
    wins: int
    losses: int
    draws: int


@dataclass(frozen=True)
class PleLeaderboardResponse:
    key: str
    title: str
    note: str
    rows: list[PleLeaderRowResponse]


@dataclass(frozen=True)
class PleMatchPersonResponse:
    name: str
    #: 명부 선수면 그 이름(기록 페이지 링크용). 아니면 `None`.
    wrestler_name: str | None


@dataclass(frozen=True)
class PleMatchResponse:
    event_title: str
    #: 이 선수의 결과 — `win` · `loss` · `draw`.
    outcome: str
    winners: list[PleMatchPersonResponse]
    losers: list[PleMatchPersonResponse]
    #: 무승부·무효면 여기에 모두 — 편을 가를 수 없다.
    drawn: list[PleMatchPersonResponse]


@dataclass(frozen=True)
class PleYearMatchesResponse:
    name: str
    year: int
    matches: list[PleMatchResponse]
