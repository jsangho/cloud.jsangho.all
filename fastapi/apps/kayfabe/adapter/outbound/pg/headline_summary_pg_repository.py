"""기사 요약 PG 어댑터 — 헤드라인 조회(`wrestling_headlines`)와 요약 캐시(`headline_summaries`)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.headline_summary_orm import HeadlineSummaryModel
from kayfabe.adapter.outbound.orm.wrestling_headline_orm import WrestlingHeadlineModel
from kayfabe.adapter.outbound.pg.wrestling_headline_pg_repository import to_headline
from kayfabe.app.ports.output.headline_summary_repository import (
    HeadlineSummaryRepository,
    StoredHeadlineSummary,
)
from kayfabe.domain.services.riser_reasons import Headline


def _to_stored(row: HeadlineSummaryModel) -> StoredHeadlineSummary:
    return StoredHeadlineSummary(
        summary_ko=row.summary_ko, model=row.model, created_at=row.created_at
    )


class HeadlineSummaryPgRepository(HeadlineSummaryRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_headline(self, url: str) -> Headline | None:
        row = (
            await self.db.execute(
                select(WrestlingHeadlineModel).where(WrestlingHeadlineModel.url == url)
            )
        ).scalar_one_or_none()
        return to_headline(row) if row is not None else None

    async def find_summary(self, url: str) -> StoredHeadlineSummary | None:
        row = (
            await self.db.execute(
                select(HeadlineSummaryModel).where(HeadlineSummaryModel.url == url)
            )
        ).scalar_one_or_none()
        return _to_stored(row) if row is not None else None

    async def save_summary(
        self, url: str, summary_ko: str, model: str
    ) -> StoredHeadlineSummary:
        # 같은 주소를 동시에 요청하면 둘 다 만들 수 있다 — 먼저 들어간 쪽을 남긴다.
        await self.db.execute(
            insert(HeadlineSummaryModel)
            .values(url=url, summary_ko=summary_ko, model=model)
            .on_conflict_do_nothing(index_elements=["url"])
        )
        stored = await self.find_summary(url)
        assert stored is not None  # 방금 넣었거나 먼저 들어가 있다
        return stored
