"""대회 영어 위키백과 첫머리 — `collect_event_wiki_profiles.py`가 채운다.

대회당 한 행(`event_slug` 유일). 외래 키는 걸지 않는다 — `ple_events.slug` 문자열로
잇는다(선수판 `wrestler_wiki_profiles`와 같은 방식).

`lead_text`는 위키 첫머리 문단 평문이다(CC BY-SA). 화면에 낼 때 `article_url`로 출처를
단다. `summary_ko`는 `lead_hash`가 같을 때만 유지된다.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class EventWikiProfileModel(Base):
    __tablename__ = "event_wiki_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    event_slug: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True
    )
    article_title: Mapped[str] = mapped_column(String(300), nullable=False)
    article_url: Mapped[str] = mapped_column(String(600), nullable=False)
    revision_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    lead_text: Mapped[str] = mapped_column(Text, nullable=False)
    lead_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    summary_ko: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
