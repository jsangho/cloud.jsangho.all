"""선수 위키 조회수 PG 어댑터."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.wiki_pageview_orm import WikiPageviewModel
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.app.ports.output.wiki_pageview_repository import WikiPageviewRepository


class WikiPageviewPgRepository(WikiPageviewRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_wrestler_names(self) -> list[str]:
        rows = await self.db.execute(
            select(WrestlerOrm.name).order_by(WrestlerOrm.name)
        )
        return [name for (name,) in rows.all() if name]

    async def latest_day(self, article_title: str) -> date | None:
        result = await self.db.execute(
            select(func.max(WikiPageviewModel.day)).where(
                WikiPageviewModel.article_title == article_title
            )
        )
        return result.scalar_one_or_none()

    async def upsert(
        self, wrestler_name: str, article_title: str, views: Mapping[date, int]
    ) -> int:
        if not views:
            return 0
        statement = insert(WikiPageviewModel).values(
            [
                {
                    "wrestler_name": wrestler_name,
                    "article_title": article_title,
                    "day": day,
                    "views": count,
                }
                for day, count in sorted(views.items())
            ]
        )
        statement = statement.on_conflict_do_update(
            constraint="uq_wiki_pageviews_article_day",
            set_={
                "views": statement.excluded.views,
                "wrestler_name": statement.excluded.wrestler_name,
                "collected_at": func.now(),
            },
        )
        await self.db.execute(statement)
        return len(views)
