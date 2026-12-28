"""레슬링 매체 RSS 헤드라인 `wrestling_headlines`

Revision ID: d4a7e2c95b18
Revises: c8f2d6a4e103
Create Date: 2026-12-28

`apps/kayfabe/scripts/collect_wrestling_headlines.py`가 채운다. 제목·출처·링크·발행
시각 + 분류(`weekly`·`ple`·`news`)·기계 번역 제목 — 본문은 두지 않는다. `/news`
화면과 주목도 급상승이 읽는다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "d4a7e2c95b18"
down_revision: str | Sequence[str] | None = "c8f2d6a4e103"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "wrestling_headlines",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("source", sa.String(80), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("url", sa.String(1000), nullable=False, unique=True),
        sa.Column("title_ko", sa.String(500), nullable=True),
        sa.Column("category", sa.String(20), nullable=True),
        sa.Column("show", sa.String(60), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "collected_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_wrestling_headlines_published_at", "wrestling_headlines", ["published_at"]
    )
    op.create_index("ix_wrestling_headlines_category", "wrestling_headlines", ["category"])


def downgrade() -> None:
    op.drop_index("ix_wrestling_headlines_category", table_name="wrestling_headlines")
    op.drop_index("ix_wrestling_headlines_published_at", table_name="wrestling_headlines")
    op.drop_table("wrestling_headlines")
