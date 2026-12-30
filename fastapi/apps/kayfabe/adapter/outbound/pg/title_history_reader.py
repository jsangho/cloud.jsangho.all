"""선수 타이틀 획득 이력 **읽기** — 이력 표와 위키 역대 재위를 합쳐 준다.

합치는 규칙은 `app/services/reign_history.merge_title_history`에 있다. 여기는 세 표
(`title_acquisitions` · `title_reigns` · 명부와 위키 프로필 링네임)를 읽어 넘길 뿐이다.
선수 기록 페이지(`TitleAcquisitionsPgRepository`)와 데이터 센터(`DataCenterPgRepository`)가
**같은 함수**를 불러야 한 선수의 벨트 수가 화면마다 달라지지 않는다.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kayfabe.adapter.outbound.orm.title_history_orm import TitleAcquisitionModel
from kayfabe.adapter.outbound.orm.title_reign_orm import TitleReignModel
from kayfabe.adapter.outbound.orm.wrestler_orm import WrestlerOrm
from kayfabe.adapter.outbound.orm.wrestler_wiki_profile_orm import (
    WrestlerWikiProfileModel,
)
from kayfabe.app.services.reign_history import (
    AcquisitionRecord,
    WikiReign,
    merge_title_history,
)


def _fold(name: str) -> str:
    return " ".join(name.split()).casefold()


async def roster_aliases(db: AsyncSession) -> dict[str, str]:
    """접은 이름 → `wrestlers.name`. 위키 프로필의 다른 링네임을 더한다.

    **한 이름이 두 선수로 갈리면 그 이름은 버린다.** 선수 자신의 이름은 언제나 자기를 가리킨다.
    """
    names = [n for (n,) in (await db.execute(select(WrestlerOrm.name))).all() if n]
    known = set(names)
    aliases: dict[str, str] = {}
    ambiguous: set[str] = set()
    profiles = await db.execute(
        select(
            WrestlerWikiProfileModel.wrestler_name, WrestlerWikiProfileModel.ring_names
        )
    )
    for name, ring_names in profiles.all():
        if name not in known:
            continue
        for alias in ring_names or []:
            key = _fold(alias)
            if key in aliases and aliases[key] != name:
                ambiguous.add(key)
            aliases.setdefault(key, name)
    for key in ambiguous:
        aliases.pop(key, None)
    for name in names:
        aliases[_fold(name)] = name
    return aliases


async def load_title_history(db: AsyncSession) -> list[AcquisitionRecord]:
    """합친 획득 이력 전체. 표가 작아(이력 ~400 · 재위 ~1000) 통째로 읽는다."""
    acquisitions = [
        AcquisitionRecord(
            competitor_name=row.competitor_name,
            belt_name=row.belt_name,
            won_at=row.won_at,
            source=row.source,
            won_at_slug=row.won_at_slug,
            match_key=row.match_key,
        )
        for row in (
            await db.execute(
                select(
                    TitleAcquisitionModel.competitor_name,
                    TitleAcquisitionModel.belt_name,
                    TitleAcquisitionModel.won_at,
                    TitleAcquisitionModel.source,
                    TitleAcquisitionModel.won_at_slug,
                    TitleAcquisitionModel.match_key,
                ).order_by(TitleAcquisitionModel.id)
            )
        ).all()
    ]
    reigns = [
        WikiReign(
            belt_name=row.belt_name,
            champion=row.champion or "",
            won_on=row.won_on.isoformat() if row.won_on else None,
            event=row.event,
            days=row.days_held,
            is_vacancy=row.is_vacancy,
        )
        for row in (
            await db.execute(
                select(
                    TitleReignModel.belt_name,
                    TitleReignModel.champion,
                    TitleReignModel.won_on,
                    TitleReignModel.event,
                    TitleReignModel.days_held,
                    TitleReignModel.is_vacancy,
                )
                # 공석 행도 읽는다 — 날짜 빈 다음 재위를 채우는 데 그 일수가 필요하다.
                .where(
                    TitleReignModel.champion.is_not(None) | TitleReignModel.is_vacancy
                )
                .order_by(TitleReignModel.belt_name, TitleReignModel.sort_order)
            )
        ).all()
    ]
    return merge_title_history(
        acquisitions=acquisitions, reigns=reigns, roster=await roster_aliases(db)
    )
