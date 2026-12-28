"""벨트별 역대 재위 PG 어댑터."""

from __future__ import annotations

import json
from datetime import date

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.championship_orm import ChampionshipTitleModel
from kayfabe.adapter.outbound.orm.title_reign_orm import TitleReignModel
from kayfabe.app.ports.output.title_reign_read_repository import (
    BeltReignRows,
    TitleReignReadRepository,
)
from kayfabe.app.ports.output.title_reign_repository import (
    BoardBelt,
    TitleReignRepository,
)
from kayfabe.app.services.wiki_title_history import TitleHistory
from kayfabe.domain.services.title_reign_summary import TitleReignEntry


class TitleReignPgRepository(TitleReignRepository, TitleReignReadRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_board_belts(self) -> list[BoardBelt]:
        rows = (
            await self.db.execute(
                select(
                    ChampionshipTitleModel.belt_name,
                    ChampionshipTitleModel.won_at,
                    ChampionshipTitleModel.champions_json,
                    ChampionshipTitleModel.team_name,
                ).order_by(ChampionshipTitleModel.id)
            )
        ).all()
        return [
            BoardBelt(
                belt_name=row.belt_name,
                won_on=_date_or_none(row.won_at),
                names=_names(row.champions_json, row.team_name),
            )
            for row in rows
        ]

    async def count_rows(self, belt_name: str) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(TitleReignModel)
            .where(TitleReignModel.belt_name == belt_name)
        )
        return int(result.scalar_one())

    async def list_by_belt(self, belt_name: str) -> BeltReignRows | None:
        rows = (
            (
                await self.db.execute(
                    select(TitleReignModel)
                    .where(TitleReignModel.belt_name == belt_name)
                    .order_by(TitleReignModel.sort_order)
                )
            )
            .scalars()
            .all()
        )
        if not rows:
            return None
        return BeltReignRows(
            source_title=rows[0].source_title,
            source_revision=rows[0].source_revision,
            entries=[
                TitleReignEntry(
                    sort_order=row.sort_order,
                    champion=row.champion,
                    is_vacancy=row.is_vacancy,
                    reign_number=row.reign_number,
                    won_on=row.won_on,
                    days_held=row.days_held,
                    is_current=row.is_current,
                    event=row.event,
                    location=row.location,
                )
                for row in rows
            ],
        )

    async def replace(self, history: TitleHistory) -> None:
        await self.db.execute(
            delete(TitleReignModel).where(
                TitleReignModel.belt_name == history.belt_name
            )
        )
        for reign in history.reigns:
            self.db.add(
                TitleReignModel(
                    belt_name=history.belt_name,
                    sort_order=reign.order,
                    lineage_number=reign.lineage_number,
                    champion=(reign.champion or None) and reign.champion[:300],
                    is_vacancy=reign.is_vacancy,
                    reign_number=reign.reign_number,
                    won_on=reign.won_on,
                    days_held=reign.days_held,
                    is_current=reign.is_current,
                    event=(reign.event or None) and reign.event[:200],
                    location=(reign.location or None) and reign.location[:200],
                    source_title=history.source_title[:200],
                    source_revision=history.source_revision,
                )
            )
        await self.db.flush()


def _date_or_none(text: str | None) -> date | None:
    try:
        return date.fromisoformat((text or "").strip()[:10])
    except ValueError:
        return None


def _names(champions_json: str, team_name: str | None) -> tuple[str, ...]:
    try:
        loaded = json.loads(champions_json or "[]")
    except ValueError:
        loaded = []
    names = (
        [str(n) for n in loaded if isinstance(n, str) and n.strip()]
        if isinstance(loaded, list)
        else []
    )
    if team_name and team_name.strip():
        names.append(team_name.strip())
    return tuple(names)
