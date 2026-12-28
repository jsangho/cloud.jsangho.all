"""헤드라인 PG 어댑터 — 적재(수집 스크립트)와 검색(`/news`)."""

from __future__ import annotations

from datetime import UTC, datetime, time, timedelta

from sqlalchemy import func, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.staff_orm import StaffOrm
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestling_headline_orm import WrestlingHeadlineModel
from kayfabe.app.ports.output.headline_read_repository import (
    HeadlineQuery,
    HeadlineReadRepository,
)
from kayfabe.app.ports.output.wrestling_headline_repository import (
    WrestlingHeadlineRepository,
)
from kayfabe.domain.services.riser_reasons import Headline, mentions_any

#: 이름 검색은 SQL `ILIKE`로 넓게 거른 뒤 낱말 경계로 다시 거른다. 넓은 쪽 상한.
_NAME_SCAN_LIMIT = 1000


def to_headline(row: WrestlingHeadlineModel) -> Headline:
    return Headline(
        source=row.source,
        title=row.title,
        url=row.url,
        published_at=row.published_at,
        title_ko=row.title_ko,
        category=row.category,
        show=row.show,
        body_names=tuple(row.body_names or ()),
    )


class WrestlingHeadlinePgRepository(
    WrestlingHeadlineRepository, HeadlineReadRepository
):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def known_names(self) -> dict[str, str | None]:
        wrestlers = (
            await self.db.execute(select(WrestlerOrm.name, WrestlerOrm.korean_name))
        ).all()
        # 지금 활동명(가면 기믹)도 이름이다 — 기사는 그 이름으로 쓴다.
        active = (
            await self.db.execute(
                select(
                    WrestlerOrm.active_ring_name, WrestlerOrm.active_korean_name
                ).where(WrestlerOrm.active_ring_name.is_not(None))
            )
        ).all()
        staff = (
            await self.db.execute(select(StaffOrm.name, StaffOrm.korean_ring_name))
        ).all()
        return {
            name: (ko or None) for name, ko in (*staff, *wrestlers, *active) if name
        }

    async def add_new(self, headlines: list[Headline]) -> int:
        rows = [
            {
                "source": h.source[:80],
                "title": h.title[:500],
                "url": h.url,
                "published_at": h.published_at,
                "category": h.category,
                "show": h.show,
                "body_names": list(h.body_names),
            }
            for h in headlines
            if len(h.url) <= 1000
        ]
        if not rows:
            return 0
        statement = (
            insert(WrestlingHeadlineModel)
            .values(rows)
            .on_conflict_do_nothing(index_elements=["url"])
            .returning(WrestlingHeadlineModel.id)
        )
        return len((await self.db.execute(statement)).all())

    async def fill_body_names(self, headlines: list[Headline]) -> int:
        """이미 있는 행 중 `body_names` 가 비어 있는(칸이 생기기 전) 것을 채운다."""
        filled = 0
        for h in headlines:
            result = await self.db.execute(
                update(WrestlingHeadlineModel)
                .where(
                    WrestlingHeadlineModel.url == h.url,
                    WrestlingHeadlineModel.body_names.is_(None),
                )
                .values(body_names=list(h.body_names))
            )
            filled += result.rowcount or 0
        return filled

    async def pending_translations(self, limit: int) -> list[tuple[int, str]]:
        rows = await self.db.execute(
            select(WrestlingHeadlineModel.id, WrestlingHeadlineModel.title)
            .where(
                WrestlingHeadlineModel.category.is_not(None),
                WrestlingHeadlineModel.title_ko.is_(None),
            )
            .order_by(WrestlingHeadlineModel.published_at.desc())
            .limit(limit)
        )
        return [(i, t) for i, t in rows.all()]

    async def save_translations(self, translations: dict[int, str]) -> None:
        for headline_id, title_ko in translations.items():
            await self.db.execute(
                update(WrestlingHeadlineModel)
                .where(WrestlingHeadlineModel.id == headline_id)
                .values(title_ko=title_ko[:500])
            )

    async def _active_names(self, name: str) -> list[str]:
        """기록 페이지는 `name`(Ludwig Kaiser)으로 묻는데 기사는 활동명으로 쓴다."""
        rows = await self.db.execute(
            select(WrestlerOrm.active_ring_name).where(
                WrestlerOrm.name == name, WrestlerOrm.active_ring_name.is_not(None)
            )
        )
        return [n for (n,) in rows.all() if n]

    async def search(self, query: HeadlineQuery) -> tuple[list[Headline], int]:
        conditions = [WrestlingHeadlineModel.category.is_not(None)]
        if query.category:
            conditions.append(WrestlingHeadlineModel.category == query.category)
        if query.show:
            conditions.append(WrestlingHeadlineModel.show == query.show)
        if query.start:
            conditions.append(
                WrestlingHeadlineModel.published_at
                >= datetime.combine(query.start, time.min, tzinfo=UTC)
            )
        if query.end:
            conditions.append(
                WrestlingHeadlineModel.published_at
                < datetime.combine(query.end + timedelta(days=1), time.min, tzinfo=UTC)
            )
        ordered = WrestlingHeadlineModel.published_at.desc()

        if query.name:
            names = [query.name, *await self._active_names(query.name)]
            conditions.append(
                or_(
                    *(
                        column.ilike(f"%{n}%")
                        for n in names
                        for column in (
                            WrestlingHeadlineModel.title,
                            WrestlingHeadlineModel.title_ko,
                        )
                    )
                )
            )
            rows = (
                (
                    await self.db.execute(
                        select(WrestlingHeadlineModel)
                        .where(*conditions)
                        .order_by(ordered)
                        .limit(_NAME_SCAN_LIMIT)
                    )
                )
                .scalars()
                .all()
            )
            hits = [r for r in rows if mentions_any(names, r.title)]
            page = hits[query.offset : query.offset + query.limit]
            return [to_headline(r) for r in page], len(hits)

        total = (
            await self.db.execute(
                select(func.count())
                .select_from(WrestlingHeadlineModel)
                .where(*conditions)
            )
        ).scalar_one()
        rows = (
            (
                await self.db.execute(
                    select(WrestlingHeadlineModel)
                    .where(*conditions)
                    .order_by(ordered)
                    .offset(query.offset)
                    .limit(query.limit)
                )
            )
            .scalars()
            .all()
        )
        return [to_headline(r) for r in rows], int(total)
