"""역대 PLE 결과 PG 어댑터 — 적재와 읽기."""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import case, delete, func, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.ple_career_result_orm import PleCareerResultModel
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestler_wiki_profile_orm import (
    WrestlerWikiProfileModel,
)
from kayfabe.app.ports.output.ple_career_record_read_repository import (
    PleCareerRecordReadRepository,
)
from kayfabe.app.ports.output.ple_career_result_repository import (
    CareerResultRow,
    PleCareerResultRepository,
)
from kayfabe.domain.services.ple_career_results import (
    CareerMatchEntry,
    MatchSide,
    YearRecord,
    match_order,
)


def outcome_counts():
    """`(승, 패, 무)` 합계 식 셋 — 목록 집계와 연도 집계가 같은 규칙으로 센다."""
    outcome = PleCareerResultModel.outcome
    return (
        func.sum(case((outcome == "win", 1), else_=0)),
        func.sum(case((outcome == "loss", 1), else_=0)),
        func.sum(case((outcome == "draw", 1), else_=0)),
    )


class PleCareerResultPgRepository(
    PleCareerResultRepository, PleCareerRecordReadRepository
):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def stored_events(self) -> set[str]:
        rows = await self.db.execute(
            select(PleCareerResultModel.event_title).distinct()
        )
        return {title for (title,) in rows.all()}

    async def replace_event(
        self,
        event_title: str,
        event_year: int,
        revision_id: int | None,
        rows: Sequence[CareerResultRow],
    ) -> int:
        await self.db.execute(
            delete(PleCareerResultModel).where(
                PleCareerResultModel.event_title == event_title
            )
        )
        self.db.add_all(
            PleCareerResultModel(
                event_title=event_title,
                event_year=event_year,
                match_key=row.match_key,
                article_title=row.article_title,
                outcome=row.outcome,
                revision_id=revision_id,
            )
            for row in rows
        )
        await self.db.flush()
        return len(rows)

    async def article_title(self, wrestler_name: str) -> str | None:
        result = await self.db.execute(
            select(WrestlerWikiProfileModel.article_title).where(
                WrestlerWikiProfileModel.wrestler_name == wrestler_name
            )
        )
        return result.scalar_one_or_none()

    async def yearly(self, article_title: str) -> list[YearRecord]:
        wins, losses, draws = outcome_counts()
        rows = await self.db.execute(
            select(PleCareerResultModel.event_year, wins, losses, draws)
            .where(PleCareerResultModel.article_title == article_title)
            .group_by(PleCareerResultModel.event_year)
            .order_by(PleCareerResultModel.event_year)
        )
        return [
            YearRecord(year=year, wins=int(w), losses=int(lo), draws=int(d))
            for year, w, lo, d in rows.all()
        ]

    async def roster_yearly(self) -> dict[str, list[YearRecord]]:
        wins, losses, draws = outcome_counts()
        name = WrestlerWikiProfileModel.wrestler_name
        year = PleCareerResultModel.event_year
        rows = await self.db.execute(
            select(name, year, wins, losses, draws)
            .join(
                PleCareerResultModel,
                PleCareerResultModel.article_title
                == WrestlerWikiProfileModel.article_title,
            )
            # 프로필만 남은 방출 선수는 순위에 세우지 않는다.
            .join(WrestlerOrm, WrestlerOrm.name == name)
            .group_by(name, year)
            .order_by(name, year)
        )
        result: dict[str, list[YearRecord]] = {}
        for who, y, w, lo, d in rows.all():
            result.setdefault(who, []).append(
                YearRecord(year=y, wins=int(w), losses=int(lo), draws=int(d))
            )
        return result

    async def year_matches(
        self, article_title: str, year: int
    ) -> list[CareerMatchEntry]:
        r = PleCareerResultModel
        mine = (
            select(r.event_title, r.match_key)
            .where(r.article_title == article_title, r.event_year == year)
            .subquery()
        )
        rows = (
            await self.db.execute(
                select(
                    r.id,
                    r.event_title,
                    r.match_key,
                    r.article_title,
                    r.outcome,
                    WrestlerWikiProfileModel.wrestler_name,
                )
                .where(
                    r.event_year == year,
                    tuple_(r.event_title, r.match_key).in_(
                        select(mine.c.event_title, mine.c.match_key)
                    ),
                )
                .outerjoin(
                    WrestlerWikiProfileModel,
                    WrestlerWikiProfileModel.article_title == r.article_title,
                )
                .order_by(r.id)
            )
        ).all()
        # 대회 순서는 **적재 순서**(목록 문서 순 = 날짜 순)다 — 표에 날짜 칸이 없다.
        first_id: dict[str, int] = {}
        grouped: dict[tuple[str, str], list[MatchSide]] = {}
        for row_id, event, key, title, outcome, wrestler in rows:
            first_id.setdefault(event, row_id)
            sides = grouped.setdefault((event, key), [])
            if all(s.article_title != title for s in sides):
                sides.append(MatchSide(title, outcome, wrestler))
        entries = [
            CareerMatchEntry(
                event_title=event,
                match_key=key,
                outcome=next(
                    s.outcome for s in sides if s.article_title == article_title
                ),
                people=tuple(sides),
            )
            for (event, key), sides in grouped.items()
        ]
        return sorted(
            entries, key=lambda e: (first_id[e.event_title], match_order(e.match_key))
        )
