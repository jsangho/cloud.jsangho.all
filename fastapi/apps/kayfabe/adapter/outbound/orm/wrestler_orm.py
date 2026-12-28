from __future__ import annotations

from pgvector.sqlalchemy import Vector
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from core.matrix.grid_oracle_database_manager import Base
from core.matrix.vault_keymaker_secret_manager import EMBEDDING_DIM


class WrestlerOrm(Base):
    __tablename__ = "wrestlers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150))
    real_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    ring_names: Mapped[str | None] = mapped_column(Text, nullable=True)
    stable_team: Mapped[str | None] = mapped_column(String(100), nullable=True)
    height: Mapped[str | None] = mapped_column(String(255), nullable=True)
    weight: Mapped[str | None] = mapped_column(String(255), nullable=True)
    birth_date: Mapped[str | None] = mapped_column(String(50), nullable=True)
    birth_place: Mapped[str | None] = mapped_column(String(150), nullable=True)
    billed_from: Mapped[str | None] = mapped_column(String(150), nullable=True)
    trainer: Mapped[str | None] = mapped_column(Text, nullable=True)
    finisher: Mapped[str | None] = mapped_column(Text, nullable=True)
    brand: Mapped[str | None] = mapped_column(String(20), nullable=True)
    #: 한글 표기(국내 팬 표기 기준) — 뉴스 제목 번역의 용어집으로 쓴다. 명부 CSV 끝 칸.
    korean_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    #: 지금 `name`이 아닌 이름으로 활동하면 그 이름(가면 기믹 등 — Ludwig Kaiser가
    #: El Grande Americano로 나온다). `name`은 기록·예측·조회수의 열쇠라 바꾸지 않고,
    #: 뉴스는 두 이름을 다 본다.
    active_ring_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    active_korean_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(EMBEDDING_DIM), nullable=True
    )
