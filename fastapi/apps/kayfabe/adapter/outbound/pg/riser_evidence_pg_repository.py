"""급상승 근거 PG 어댑터 — 재위 표·PLE 카드·헤드라인 표를 읽는다."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import and_, or_, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.ple_orm import PleEventModel, PleMatchModel
from kayfabe.adapter.outbound.orm.title_reign_orm import TitleReignModel
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestling_headline_orm import WrestlingHeadlineModel
from kayfabe.adapter.outbound.pg.wrestling_headline_pg_repository import to_headline
from kayfabe.app.ports.output.riser_evidence_repository import RiserEvidenceRepository
from kayfabe.domain.services.riser_reasons import Headline, PleAppearance, TitleChange


def _strings(value: object) -> Iterator[str]:
    """카드 JSON 안의 문자열을 전부 — 이름이 어느 칸에 있든 찾게 한다."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _card_text(card_json: str) -> str:
    try:
        return " | ".join(_strings(json.loads(card_json)))
    except (TypeError, ValueError):
        return ""


class RiserEvidencePgRepository(RiserEvidenceRepository):
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def title_changes_between(self, start: date, end: date) -> list[TitleChange]:
        won = (
            (
                await self.db.execute(
                    select(TitleReignModel).where(
                        TitleReignModel.won_on.between(start, end),
                        TitleReignModel.is_vacancy.is_(False),
                        TitleReignModel.champion.is_not(None),
                    )
                )
            )
            .scalars()
            .all()
        )
        if not won:
            return []
        # 각 재위 바로 앞 행 = 그 재위가 끝낸 보유자(공석 행이면 보유자 없음).
        keys = [(r.belt_name, r.sort_order - 1) for r in won]
        before_rows = (
            (
                await self.db.execute(
                    select(TitleReignModel).where(
                        tuple_(
                            TitleReignModel.belt_name, TitleReignModel.sort_order
                        ).in_(keys)
                    )
                )
            )
            .scalars()
            .all()
        )
        before = {(r.belt_name, r.sort_order): r for r in before_rows}
        changes: list[TitleChange] = []
        for reign in won:
            prev = before.get((reign.belt_name, reign.sort_order - 1))
            changes.append(
                TitleChange(
                    belt_name=reign.belt_name,
                    champion=reign.champion or "",
                    won_on=reign.won_on or start,
                    previous_champion=(
                        prev.champion
                        if prev is not None and not prev.is_vacancy
                        else None
                    ),
                )
            )
        return changes

    async def ple_appearances_between(
        self, start: date, end: date
    ) -> list[PleAppearance]:
        rows = (
            await self.db.execute(
                select(
                    PleEventModel.label,
                    PleEventModel.start_date,
                    PleMatchModel.card_json,
                    PleMatchModel.winner_name,
                )
                .join(PleMatchModel, PleMatchModel.event_id == PleEventModel.id)
                .where(
                    or_(
                        PleEventModel.start_date.between(start, end),
                        and_(
                            PleEventModel.end_date.is_not(None),
                            PleEventModel.end_date.between(start, end),
                        ),
                    )
                )
            )
        ).all()
        return [
            PleAppearance(
                event_label=label,
                event_date=start_date or start,
                card_text=_card_text(card_json),
                winner_name=winner_name,
            )
            for label, start_date, card_json, winner_name in rows
        ]

    async def name_aliases(self) -> dict[str, tuple[str, ...]]:
        rows = await self.db.execute(
            select(WrestlerOrm.name, WrestlerOrm.active_ring_name).where(
                WrestlerOrm.active_ring_name.is_not(None)
            )
        )
        return {name: (alias,) for name, alias in rows.all() if alias}

    async def headlines_between(self, start: date, end: date) -> list[Headline]:
        lo = datetime.combine(start, time.min, tzinfo=UTC)
        hi = datetime.combine(end + timedelta(days=1), time.min, tzinfo=UTC)
        rows = (
            (
                await self.db.execute(
                    select(WrestlingHeadlineModel).where(
                        WrestlingHeadlineModel.published_at >= lo,
                        WrestlingHeadlineModel.published_at < hi,
                        # 분류 필터는 걸지 않는다(2026-12-28) — WWE 선수가 타 단체(AAA)에
                        # 나온 기사가 곧 조회수 급등의 원인일 수 있다. `/news` 는 그대로
                        # WWE 무대 제목만 낸다(`search`).
                    )
                )
            )
            .scalars()
            .all()
        )
        return [to_headline(r) for r in rows]
