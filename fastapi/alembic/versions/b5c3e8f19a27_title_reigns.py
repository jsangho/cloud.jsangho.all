"""벨트별 역대 재위 표 `title_reigns`

Revision ID: b5c3e8f19a27
Revises: a91e4c7d2f58
Create Date: 2026-12-28

위키 타이틀 이력 문서의 거울이다(`apps/kayfabe/scripts/sync_title_reigns_from_wiki.py`).
`title_acquisitions`와 섞지 않는다 — 이 표는 출처가 하나이고 벨트 단위로 통째 다시
쓴다. 섞으면 어느 행을 지워도 되는지 알 수 없다.

`downgrade()`는 표를 떨어뜨린다. 데이터는 동기화를 다시 돌리면 그대로 돌아온다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b5c3e8f19a27"
down_revision: str | Sequence[str] | None = "a91e4c7d2f58"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "title_reigns",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("belt_name", sa.String(200), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("lineage_number", sa.Integer(), nullable=True),
        sa.Column("champion", sa.String(300), nullable=True),
        sa.Column("is_vacancy", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("reign_number", sa.Integer(), nullable=True),
        sa.Column("won_on", sa.Date(), nullable=True),
        sa.Column("days_held", sa.Integer(), nullable=True),
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("event", sa.String(200), nullable=True),
        sa.Column("location", sa.String(200), nullable=True),
        sa.Column("source_title", sa.String(200), nullable=False),
        sa.Column("source_revision", sa.String(32), nullable=True),
        sa.Column(
            "synced_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_title_reigns_belt_name", "title_reigns", ["belt_name"])


def downgrade() -> None:
    op.drop_index("ix_title_reigns_belt_name", table_name="title_reigns")
    op.drop_table("title_reigns")
