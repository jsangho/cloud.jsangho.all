"""선수 위키 프로필 PG 어댑터."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestler_wiki_profile_orm import (
    WrestlerWikiProfileModel,
)
from kayfabe.app.ports.output.wrestler_wiki_profile_read_repository import (
    WrestlerWikiProfileReadRepository,
)
from kayfabe.app.ports.output.wrestler_wiki_profile_repository import (
    WrestlerWikiProfileRepository,
)
from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile


class WrestlerWikiProfilePgRepository(
    WrestlerWikiProfileRepository, WrestlerWikiProfileReadRepository
):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_wrestler_names(self) -> list[str]:
        rows = await self.db.execute(
            select(WrestlerOrm.name).order_by(WrestlerOrm.name)
        )
        return [name for (name,) in rows.all() if name]

    async def find(self, wrestler_name: str) -> WrestlerWikiProfile | None:
        row = await self.db.scalar(
            select(WrestlerWikiProfileModel).where(
                WrestlerWikiProfileModel.wrestler_name == wrestler_name
            )
        )
        return _to_entity(row) if row is not None else None

    async def upsert(self, profile: WrestlerWikiProfile) -> None:
        values = {
            "wrestler_name": profile.wrestler_name,
            "article_title": profile.article_title,
            "article_url": profile.article_url,
            "revision_id": profile.revision_id,
            "ring_names": list(profile.ring_names),
            "debut": profile.debut,
            "retired": profile.retired,
            "lead_text": profile.lead_text,
            "lead_hash": profile.lead_hash,
            "summary_ko": profile.summary_ko,
            "summary_model": profile.summary_model,
        }
        stmt = insert(WrestlerWikiProfileModel).values(**values)
        stmt = stmt.on_conflict_do_update(
            index_elements=[WrestlerWikiProfileModel.wrestler_name],
            set_={
                **{k: stmt.excluded[k] for k in values if k != "wrestler_name"},
                "fetched_at": func.now(),
            },
        )
        await self.db.execute(stmt)


def _to_entity(row: WrestlerWikiProfileModel) -> WrestlerWikiProfile:
    return WrestlerWikiProfile(
        wrestler_name=row.wrestler_name,
        article_title=row.article_title,
        article_url=row.article_url,
        revision_id=row.revision_id,
        # JSONB는 list로 돌아온다 — 엔티티는 튜플이다.
        ring_names=tuple(str(n) for n in (row.ring_names or [])),
        debut=row.debut,
        retired=row.retired,
        lead_text=row.lead_text,
        lead_hash=row.lead_hash,
        summary_ko=row.summary_ko,
        summary_model=row.summary_model,
        fetched_at=row.fetched_at,
    )
