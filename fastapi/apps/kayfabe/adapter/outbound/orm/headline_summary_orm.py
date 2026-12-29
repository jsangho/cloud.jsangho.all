"""위클리·PLE 리포트 기사의 한국어 요약 — `/news` 팝업이 읽는다.

**요약만** 둔다. 원문 본문은 저장하지 않는다(저작권 부담을 줄이려는 결정 · 2026-12-29) —
처음 요청 때 원문을 읽어 요약을 만들고 본문은 버린다. 다음 요청부터는 이 행을 그대로 준다.

`url`이 유일하다 — `wrestling_headlines.url` 과 같은 값이다. 외래 키는 걸지 않는다:
헤드라인 표는 수집 스크립트가 따로 다루고, 이 표는 그 위의 캐시일 뿐이다.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class HeadlineSummaryModel(Base):
    __tablename__ = "headline_summaries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(
        String(1000), nullable=False, unique=True, index=True
    )
    #: 평문 요약 — 줄마다 `- ` 로 시작한다(마크다운 없음).
    summary_ko: Mapped[str] = mapped_column(Text, nullable=False)
    #: 요약을 만든 모델 이름(`openai/gpt-oss-120b`).
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
