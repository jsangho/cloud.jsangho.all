"""대회 위키 첫머리 PG 어댑터."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.event_wiki_profile_orm import EventWikiProfileModel
from kayfabe.adapter.outbound.orm.ple_orm import PleEventModel
from kayfabe.app.ports.output.event_wiki_profile_read_repository import (
    EventWikiProfileReadRepository,
)
from kayfabe.app.ports.output.event_wiki_profile_repository import (
    EventWikiProfileRepository,
)
from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile


class EventWikiProfilePgRepository(
    EventWikiProfileRepository, EventWikiProfileReadRepository
):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_event_slugs(self) -> list[str]:
        rows = await self.db.execute(
            select(PleEventModel.slug).order_by(
                PleEventModel.start_date, PleEventModel.slug
            )
        )
        return [slug for (slug,) in rows.all() if slug]

    async def find(self, event_slug: str) -> EventWikiProfile | None:
        row = await self.db.scalar(
            select(EventWikiProfileModel).where(
                EventWikiProfileModel.event_slug == event_slug
            )
        )
        return _to_entity(row) if row is not None else None

    async def upsert(self, profile: EventWikiProfile) -> None:
        values = {
            "event_slug": profile.event_slug,
            "article_title": profile.article_title,
            "article_url": profile.article_url,
            "revision_id": profile.revision_id,
            "lead_text": profile.lead_text,
            "lead_hash": profile.lead_hash,
            "summary_ko": profile.summary_ko,
            "summary_model": profile.summary_model,
        }
        stmt = insert(EventWikiProfileModel).values(**values)
        stmt = stmt.on_conflict_do_update(
            index_elements=[EventWikiProfileModel.event_slug],
            set_={
                **{k: stmt.excluded[k] for k in values if k != "event_slug"},
                "fetched_at": func.now(),
            },
        )
        await self.db.execute(stmt)


def _to_entity(row: EventWikiProfileModel) -> EventWikiProfile:
    return EventWikiProfile(
        event_slug=row.event_slug,
        article_title=row.article_title,
        article_url=row.article_url,
        revision_id=row.revision_id,
        lead_text=row.lead_text,
        lead_hash=row.lead_hash,
        summary_ko=row.summary_ko,
        summary_model=row.summary_model,
        fetched_at=row.fetched_at,
    )
