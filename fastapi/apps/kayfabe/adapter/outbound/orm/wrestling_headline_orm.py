"""레슬링 매체 RSS 헤드라인 — `/news` 화면과 급상승의 「왜 떴나」가 읽는다.

**제목·출처·링크·발행 시각만** 둔다. 본문은 저장하지 않는다 — 화면은 제목을 보여 주고
원문으로 보낼 뿐이다. 수집할 때 본문에서 찾은 **명부 이름 목록**(`body_names`)만 남긴다
(2026-12-28) — 제목이 이름을 감춘 기사를 급상승 근거로 잇는 데 쓰고, 본문 글은 버린다.
예측 코퍼스(`prediction_knowledge_*`)와는 별개 표다: 여기 들어온 것은 근거 문서가 아니라
링크 목록이다.

`url`이 유일하다 — 같은 기사를 다시 받으면 건너뛴다.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class WrestlingHeadlineModel(Base):
    __tablename__ = "wrestling_headlines"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    #: 매체 도메인(`www.fightful.com`).
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False, unique=True)
    #: 기계 번역(한국어). 번역 전·실패면 NULL — 다음 수집 때 다시 시도한다.
    title_ko: Mapped[str | None] = mapped_column(String(500), nullable=True)
    #: `weekly` · `ple` · `news`. NULL이면 WWE와 무관한 제목이라 화면에 내지 않는다.
    category: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    #: 위클리면 쇼 이름, PLE면 대회 이름.
    show: Mapped[str | None] = mapped_column(String(60), nullable=True)
    #: 본문(RSS 요약)에 나온 명부 이름. NULL이면 이 칸이 생기기 전에 넣은 행이다.
    body_names: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    #: 피드가 밝힌 발행 시각(UTC). 화면의 「그 주」는 이 값으로 자른다.
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
