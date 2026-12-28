"""벨트별 역대 재위 — 위키 타이틀 이력 문서의 **거울**이다.

`title_acquisitions`(선수별 획득 이력 · 카탈로그·보드·손으로 넣은 행이 섞여 있다)와
**따로 둔다.** 이 표는 한 출처(위키 이력 문서)만 담고 벨트 단위로 통째 다시 쓴다 —
섞으면 어느 행을 지워도 되는지 알 수 없게 된다.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class TitleReignModel(Base):
    __tablename__ = "title_reigns"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    #: 보드가 부르는 벨트 이름(`championship_titles.belt_name`).
    belt_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    #: 문서 안 순서. 공석 행도 자리를 가진다.
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    lineage_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    #: 공석이면 `NULL`.
    champion: Mapped[str | None] = mapped_column(String(300), nullable=True)
    is_vacancy: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    reign_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    #: 재위는 획득일, 공석은 공석이 된 날. 날이 없는 옛 기록은 `NULL`.
    won_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    #: 끝난 재위의 일수. **지금 재위는 `NULL`** — 읽는 쪽이 오늘 기준으로 센다.
    days_held: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    event: Mapped[str | None] = mapped_column(String(200), nullable=True)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    source_title: Mapped[str] = mapped_column(String(200), nullable=False)
    source_revision: Mapped[str | None] = mapped_column(String(32), nullable=True)
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
