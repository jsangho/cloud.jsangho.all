"""데이터 센터 Postgres 어댑터 — 읽기 전용 (Phase 2).

**세지 않는다. 읽어만 준다.** 집계는 `app/services/data_center_stats.py`가 한다.

쿼리는 넷뿐이다: `wrestlers` 전체 · `ple_matches` ⨝ `ple_events` 전체 ·
`title_acquisitions` 전체 · 카운트 둘. 지금 규모(178 · 68 · 367)에서 이게 가장 단순하고,
선수별 전적이 어차피 전체 경기를 봐야 나오므로 부분 조회로 얻을 것도 없다.
"""

from __future__ import annotations

import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.championship_orm import ChampionshipTitleModel
from kayfabe.adapter.outbound.orm.ple_career_result_orm import PleCareerResultModel
from kayfabe.adapter.outbound.orm.ple_orm import PleEventModel, PleMatchModel
from kayfabe.adapter.outbound.orm.staff_orm import StaffOrm
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestler_wiki_profile_orm import (
    WrestlerWikiProfileModel,
)
from kayfabe.adapter.outbound.pg.ple_career_result_pg_repository import (
    outcome_counts,
)
from kayfabe.adapter.outbound.pg.title_history_reader import load_title_history
from kayfabe.app.ports.output.data_center_repository import DataCenterRepository
from kayfabe.app.services.data_center_stats import (
    MatchRow,
    OverviewCounts,
    StaffRow,
    TitleRow,
    WrestlerRow,
)
from kayfabe.domain.services.ple_career_results import YearRecord

logger = logging.getLogger("uvicorn.error")

FINISHED = "finished"


class DataCenterPgRepository(DataCenterRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_wrestlers(self) -> list[WrestlerRow]:
        result = await self.db.execute(
            select(
                WrestlerOrm.name,
                WrestlerOrm.brand,
                WrestlerOrm.real_name,
                WrestlerOrm.birth_date,
                WrestlerOrm.birth_place,
                WrestlerOrm.billed_from,
                WrestlerOrm.trainer,
                WrestlerOrm.finisher,
                WrestlerOrm.stable_team,
            ).order_by(WrestlerOrm.name)
        )
        rows = [
            WrestlerRow(
                name=row.name,
                brand=row.brand,
                real_name=row.real_name,
                birth_date=row.birth_date,
                birth_place=row.birth_place,
                billed_from=row.billed_from,
                trainer=row.trainer,
                finisher=row.finisher,
                stable_team=row.stable_team,
            )
            for row in result.all()
        ]
        logger.info("[DataCenterPgRepository] list_wrestlers <- count=%d", len(rows))
        return rows

    async def list_staff(self) -> list[StaffRow]:
        result = await self.db.execute(
            select(
                StaffOrm.name,
                StaffOrm.group_label,
                StaffOrm.role,
                StaffOrm.korean_ring_name,
                StaffOrm.wrestling_experience,
                StaffOrm.birth_date,
            ).order_by(StaffOrm.name)
        )
        rows = [
            StaffRow(
                name=row.name,
                group_label=row.group_label,
                role=row.role,
                korean_ring_name=row.korean_ring_name,
                wrestling_experience=row.wrestling_experience,
                birth_date=row.birth_date,
            )
            for row in result.all()
        ]
        logger.info("[DataCenterPgRepository] list_staff <- count=%d", len(rows))
        return rows

    async def list_matches(self) -> list[MatchRow]:
        result = await self.db.execute(
            select(
                PleEventModel.slug,
                PleEventModel.label,
                PleEventModel.month,
                PleEventModel.year,
                PleEventModel.status.label("event_status"),
                PleMatchModel.match_key,
                PleMatchModel.title,
                PleMatchModel.format,
                PleMatchModel.card_json,
                PleMatchModel.winner_pick,
                PleMatchModel.winner_name,
                PleMatchModel.status,
            )
            .join(PleMatchModel, PleMatchModel.event_id == PleEventModel.id)
            .order_by(PleEventModel.year, PleEventModel.month, PleMatchModel.sort_order)
        )
        rows = [
            MatchRow(
                event_slug=row.slug,
                event_label=row.label,
                month=row.month,
                year=row.year,
                event_status=row.event_status,
                match_key=row.match_key,
                title=row.title,
                format=row.format,
                card_json=row.card_json,
                winner_pick=row.winner_pick,
                winner_name=row.winner_name,
                status=row.status,
            )
            for row in result.all()
        ]
        logger.info("[DataCenterPgRepository] list_matches <- count=%d", len(rows))
        return rows

    async def list_title_acquisitions(self) -> list[TitleRow]:
        # 이력 표 + 위키 역대 재위 — 선수 기록 페이지와 **같은 함수**로 읽는다.
        history = await load_title_history(self.db)
        rows = sorted(
            (
                TitleRow(
                    competitor_name=row.competitor_name,
                    belt_name=row.belt_name,
                    won_at=row.won_at,
                )
                for row in history
            ),
            key=lambda r: r.competitor_name,
        )
        logger.info(
            "[DataCenterPgRepository] list_title_acquisitions <- count=%d", len(rows)
        )
        return rows

    async def career_ple_records(self) -> dict[str, YearRecord]:
        wins, losses, draws = outcome_counts()
        rows = await self.db.execute(
            select(WrestlerWikiProfileModel.wrestler_name, wins, losses, draws)
            .join(
                PleCareerResultModel,
                PleCareerResultModel.article_title
                == WrestlerWikiProfileModel.article_title,
            )
            .group_by(WrestlerWikiProfileModel.wrestler_name)
        )
        return {
            name: YearRecord(year=0, wins=int(w), losses=int(lo), draws=int(d))
            for name, w, lo, d in rows.all()
        }

    async def count_overview(self) -> OverviewCounts:
        # 스칼라 서브쿼리 다섯을 SELECT 하나에 싣는다 — 왕복 한 번.
        def count_of(model):  # noqa: ANN001, ANN202
            return select(func.count()).select_from(model).scalar_subquery()

        finished_events = (
            select(func.count())
            .select_from(PleEventModel)
            .where(PleEventModel.status == FINISHED)
            .scalar_subquery()
        )
        row = (
            await self.db.execute(
                select(
                    count_of(WrestlerOrm).label("wrestlers"),
                    count_of(PleEventModel).label("events"),
                    finished_events.label("finished_events"),
                    count_of(ChampionshipTitleModel).label("belts"),
                )
            )
        ).one()
        # 획득 수는 합친 이력으로 센다 — 이력 표 행 수를 세면 목록·벨트 화면과 어긋난다.
        titles = len(await load_title_history(self.db))
        return OverviewCounts(
            wrestlers=int(row.wrestlers),
            title_acquisitions=titles,
            events=int(row.events),
            finished_events=int(row.finished_events),
            championship_belts=int(row.belts),
        )
