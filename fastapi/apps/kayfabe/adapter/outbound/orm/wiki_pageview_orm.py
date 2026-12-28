"""선수 위키 문서의 일별 조회수 — 주목도 신호.

## 누수 규칙 (예측에 쓸 때)

대회 D를 예측할 때는 **`day < D`인 행만** 읽는다. 대회 당일·이후 조회수는 결과를
본 사람들이 만든 값이다(2026-12-28 실측: Iyo Sky는 공석 발표 다음 날 평소의 3배).
지난 날의 조회수는 확정값이라 다시 받아도 바뀌지 않으므로, `collected_at`이 아니라
`day`로 자르면 된다.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class WikiPageviewModel(Base):
    __tablename__ = "wiki_pageviews"
    __table_args__ = (
        UniqueConstraint("article_title", "day", name="uq_wiki_pageviews_article_day"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    #: `wrestlers.name` — 화면과 예측이 선수를 찾는 열쇠.
    wrestler_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    #: 조회한 정규 문서 제목.
    article_title: Mapped[str] = mapped_column(String(300), nullable=False)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    views: Mapped[int] = mapped_column(Integer, nullable=False)
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
