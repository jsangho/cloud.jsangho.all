"""데이터 센터 출력 포트 — **읽기만 한다** (Phase 2).

리포지토리는 행을 읽어 오는 일만 맡고, 세는 일은 `app/services/data_center_stats.py`가
한다. 그래야 집계 규칙이 DB 없이 테스트된다.

**지금 규모에서는 전부 읽어 메모리에서 접는다** (경기 68 · 선수 178 · 타이틀 367).
선수별 전적은 어차피 모든 경기를 훑어야 나오므로 부분만 읽어도 이득이 없다.
경기가 수천 건이 되면 집계 테이블이나 SQL 집계로 옮긴다 — 그 경계를 여기 적어 둔다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.services.data_center_stats import (
    MatchRow,
    OverviewCounts,
    StaffRow,
    TitleRow,
    WrestlerRow,
)
from kayfabe.domain.services.ple_career_results import YearRecord


class DataCenterRepository(ABC):
    """`/data-center/*` 라우터가 쓰는 읽기 포트."""

    @abstractmethod
    async def list_wrestlers(self) -> list[WrestlerRow]:
        """`wrestlers` 전체. **데이터 센터의 선수 원본은 이 표다** (§1)."""
        ...

    @abstractmethod
    async def list_staff(self) -> list[StaffRow]:
        """`wwe_staff` 전체. 생일 보드와 관계자 명부가 같은 행을 쓴다."""
        ...

    @abstractmethod
    async def list_matches(self) -> list[MatchRow]:
        """`ple_matches` 전체 + 그 대회 정보(월·연도·상태)."""
        ...

    @abstractmethod
    async def list_title_acquisitions(self) -> list[TitleRow]:
        """`title_acquisitions` 전체."""
        ...

    @abstractmethod
    async def career_ple_records(self) -> dict[str, YearRecord]:
        """`wrestlers.name` → 역대 PLE 통산 전적(`ple_career_results` 합계).

        선수 위키 프로필(`wrestler_wiki_profiles`)이 있는 선수만 담는다 — 결과표의
        사람은 위키 문서 제목으로 적혀 있어 프로필이 없으면 잇지 못한다.
        """
        ...

    @abstractmethod
    async def count_overview(self) -> OverviewCounts:
        """개요 카드의 개수 다섯 — 선수·획득 이력·대회(전체·종료)·현 보드 벨트.

        **한 번에** 돌려준다. 개요 응답 시간은 행 수가 아니라 DB 왕복 수가 정한다.
        """
        ...
