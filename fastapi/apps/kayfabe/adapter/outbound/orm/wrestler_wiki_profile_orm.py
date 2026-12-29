"""선수 영어 위키백과 프로필 — `collect_wrestler_wiki_profiles.py`가 채운다.

선수당 한 행(`wrestler_name` 유일). 외래 키는 걸지 않는다 — `wiki_pageviews`와 같이
`wrestlers.name` 문자열로 잇는다. 명부에서 빠진 선수의 행은 남는다(조회만 안 된다).

`lead_text`는 위키 첫머리 문단 평문이다(CC BY-SA). 화면에 낼 때 `article_url`로 출처를
단다. `summary_ko`는 `lead_hash`가 같을 때만 유지된다.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class WrestlerWikiProfileModel(Base):
    __tablename__ = "wrestler_wiki_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    wrestler_name: Mapped[str] = mapped_column(
        String(200), nullable=False, unique=True, index=True
    )
    article_title: Mapped[str] = mapped_column(String(300), nullable=False)
    article_url: Mapped[str] = mapped_column(String(600), nullable=False)
    revision_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    #: 문자열 목록. 정보 상자에서 깔끔히 읽히지 않으면 빈 목록.
    ring_names: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    debut: Mapped[str | None] = mapped_column(String(100), nullable=True)
    retired: Mapped[str | None] = mapped_column(String(100), nullable=True)
    lead_text: Mapped[str] = mapped_column(Text, nullable=False)
    lead_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    summary_ko: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
