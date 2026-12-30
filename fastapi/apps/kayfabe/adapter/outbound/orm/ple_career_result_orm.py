"""역대 PLE 결과표의 **선수 한 명 × 경기 하나** — `sync_ple_career_results.py`가 채운다.

이 사이트가 예측하는 경기(`ple_matches`)와는 다른 표다. 저쪽은 2026년 카드와 결과이고,
이쪽은 위키 목록에 있는 1985년 이후 모든 PLE의 결과표에서 읽은 **통산 전적의 재료**다.

사람은 **위키 문서 정규 제목**(`article_title`)으로 적는다. 명부와는
`wrestler_wiki_profiles.article_title`로 잇는다 — 링네임은 시대마다 달라서
(`Stardust` = `Cody Rhodes`) 문자열로 이으면 옛 경기가 빠진다. 명부에 없는 사람의 행도
남긴다. 나중에 그 선수가 명부에 들어오면 다시 받지 않아도 전적이 생긴다.

대회 단위로 통째 교체한다(`event_title`의 행을 지우고 다시 넣는다).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base


class PleCareerResultModel(Base):
    __tablename__ = "ple_career_results"
    __table_args__ = (
        UniqueConstraint(
            "event_title",
            "match_key",
            "article_title",
            name="uq_ple_career_results_event_match_person",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    #: 대회 위키 문서 제목(`WrestleMania XL`).
    event_title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    #: 위키 목록의 연도 절. 연도별 전적의 열쇠다.
    event_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    #: 대회 안의 경기 열쇠 — 표 번호와 경기 번호(`t2m5`).
    match_key: Mapped[str] = mapped_column(String(20), nullable=False)
    #: 선수 위키 문서 정규 제목(리다이렉트를 따라간 뒤).
    article_title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    #: `win` · `loss` · `draw`.
    outcome: Mapped[str] = mapped_column(String(10), nullable=False)
    revision_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
