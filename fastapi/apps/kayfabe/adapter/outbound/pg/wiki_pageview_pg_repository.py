"""선수 위키 조회수 PG 어댑터."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.wiki_pageview_orm import WikiPageviewModel
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.app.ports.output.wiki_interest_port import WikiInterestPort
from kayfabe.app.ports.output.wiki_pageview_read_repository import (
    WikiPageviewReadRepository,
)
from kayfabe.app.ports.output.wiki_pageview_repository import WikiPageviewRepository
from kayfabe.domain.services.pageview_trend import WeekTotal


class WikiPageviewPgRepository(
    WikiPageviewRepository, WikiPageviewReadRepository, WikiInterestPort
):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_wrestler_names(self) -> list[str]:
        rows = await self.db.execute(
            select(WrestlerOrm.name).order_by(WrestlerOrm.name)
        )
        return [name for (name,) in rows.all() if name]

    async def latest_collected_day(self) -> date | None:
        result = await self.db.execute(select(func.max(WikiPageviewModel.day)))
        return result.scalar_one_or_none()

    async def daily_views(
        self, wrestler_name: str, start: date, end: date
    ) -> list[tuple[date, int]]:
        rows = await self.db.execute(
            select(WikiPageviewModel.day, func.sum(WikiPageviewModel.views))
            .where(
                WikiPageviewModel.wrestler_name == wrestler_name,
                WikiPageviewModel.day.between(start, end),
            )
            .group_by(WikiPageviewModel.day)
            .order_by(WikiPageviewModel.day)
        )
        return [(day, int(views)) for day, views in rows.all()]

    async def totals_between(self, start: date, end: date) -> dict[str, WeekTotal]:
        rows = await self.db.execute(
            select(
                WikiPageviewModel.wrestler_name,
                func.sum(WikiPageviewModel.views),
                func.count(func.distinct(WikiPageviewModel.day)),
            )
            .where(
                WikiPageviewModel.day.between(start, end),
                # 명부에서 빠진 선수는 비교 대상이 아니다(포트 독스트링).
                WikiPageviewModel.wrestler_name.in_(select(WrestlerOrm.name)),
            )
            .group_by(WikiPageviewModel.wrestler_name)
        )
        return {
            name: WeekTotal(views=int(views), days=int(days))
            for name, views, days in rows.all()
        }

    async def article_titles(self, wrestler_names: list[str]) -> dict[str, str]:
        if not wrestler_names:
            return {}
        rows = await self.db.execute(
            select(
                WikiPageviewModel.wrestler_name,
                WikiPageviewModel.article_title,
                func.sum(WikiPageviewModel.views).label("total"),
            )
            .where(WikiPageviewModel.wrestler_name.in_(wrestler_names))
            .group_by(WikiPageviewModel.wrestler_name, WikiPageviewModel.article_title)
            .order_by(
                WikiPageviewModel.wrestler_name,
                func.sum(WikiPageviewModel.views).desc(),
            )
        )
        titles: dict[str, str] = {}
        for name, title, _total in rows.all():
            titles.setdefault(name, title)
        return titles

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
