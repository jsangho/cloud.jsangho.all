"""대회 관중 수·경기 시간 PG 어댑터."""

from __future__ import annotations

import json
import logging

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.ple_orm import PleEventModel, PleMatchModel
from kayfabe.adapter.outbound.pg.agent_prediction_pg_repository import (
    options_from_card,
)
from kayfabe.app.ports.output.event_facts_repository import (
    EventFactsChange,
    EventFactsRepository,
    EventFactsTarget,
)
from kayfabe.domain.services.wiki_result_pairing import MatchCandidate

logger = logging.getLogger(__name__)

FINISHED = "finished"


class EventFactsPgRepository(EventFactsRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_finished(
        self, event_slug: str | None = None
    ) -> list[EventFactsTarget]:
        query = (
            select(PleEventModel)
            .where(PleEventModel.status == FINISHED)
            .order_by(PleEventModel.start_date, PleEventModel.slug)
        )
        if event_slug is not None:
            query = query.where(PleEventModel.slug == event_slug)
        events = (await self.db.execute(query)).scalars().all()

        targets: list[EventFactsTarget] = []
        for event in events:
            rows = (
                await self.db.execute(
                    select(
                        PleMatchModel.match_key,
                        PleMatchModel.title,
                        PleMatchModel.card_json,
                        PleMatchModel.duration_seconds,
                    )
                    .where(PleMatchModel.event_id == event.id)
                    .order_by(PleMatchModel.sort_order)
                )
            ).all()
            targets.append(
                EventFactsTarget(
                    slug=event.slug,
                    attendance=event.attendance,
                    candidates=tuple(
                        MatchCandidate(
                            key=row.match_key,
                            title=row.title,
                            participants=_participants(row.card_json, row.match_key),
                        )
                        for row in rows
                    ),
                    durations={
                        row.match_key: row.duration_seconds
                        for row in rows
                        if row.duration_seconds is not None
                    },
                )
            )
        return targets

    async def save(self, change: EventFactsChange) -> None:
        event_id = (
            await self.db.execute(
                select(PleEventModel.id).where(PleEventModel.slug == change.slug)
            )
        ).scalar_one()
        if change.attendance is not None:
            await self.db.execute(
                update(PleEventModel)
                .where(PleEventModel.id == event_id)
                .values(attendance=change.attendance)
            )
        for match_key, seconds in change.durations.items():
            await self.db.execute(
                update(PleMatchModel)
                .where(
                    PleMatchModel.event_id == event_id,
                    PleMatchModel.match_key == match_key,
                )
                .values(duration_seconds=seconds)
            )


def _participants(card_json: str, match_key: str) -> tuple[str, ...]:
    """결과 확정과 **같은 규칙**(`options_from_card`)으로 참가자 이름을 뽑는다."""
    try:
        card = json.loads(card_json)
    except (TypeError, ValueError):
        logger.warning(
            "[kayfabe.event_facts] 카드 JSON 판독 실패 | match=%s", match_key
        )
        return ()
    if not isinstance(card, dict):
        return ()
    return tuple(option.name for option in options_from_card(card))
