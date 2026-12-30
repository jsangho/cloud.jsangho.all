"""경기별 대회 전 보도 PG 어댑터."""

from __future__ import annotations

from datetime import UTC, date, datetime, time

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.knowledge_chunk_orm import KnowledgeChunkModel
from kayfabe.adapter.outbound.orm.ple_orm import PleEventModel, PleMatchModel
from kayfabe.app.ports.output.match_press_read_repository import (
    MatchPressReadRepository,
)
from kayfabe.domain.services.match_press import CorpusDocument, MatchCard


class MatchPressPgRepository(MatchPressReadRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def event_cards(self, event_slug: str) -> tuple[date, list[MatchCard]] | None:
        event = await self.db.scalar(
            select(PleEventModel).where(PleEventModel.slug == event_slug)
        )
        if event is None or event.start_date is None:
            return None
        rows = await self.db.execute(
            select(PleMatchModel.match_key, PleMatchModel.card_json)
            .where(PleMatchModel.event_id == event.id)
            .order_by(PleMatchModel.sort_order, PleMatchModel.id)
        )
        return event.start_date, [MatchCard(key, card) for key, card in rows.all()]

    async def corpus_documents(self, before: date) -> list[CorpusDocument]:
        # 주소 하나가 청크 여럿이다 — 제목·출처는 같고, 수집 시각은 가장 이른 것을 쓴다.
        cutoff = datetime.combine(before, time.min, tzinfo=UTC)
        rows = await self.db.execute(
            select(
                KnowledgeChunkModel.source_url,
                func.max(KnowledgeChunkModel.title),
                func.max(KnowledgeChunkModel.source_domain),
                func.min(KnowledgeChunkModel.collected_at),
            )
            .where(KnowledgeChunkModel.collected_at < cutoff)
            .group_by(KnowledgeChunkModel.source_url)
        )
        return [
            CorpusDocument(url=url, title=title or "", domain=domain, collected_at=at)
            for url, title, domain, at in rows.all()
        ]
