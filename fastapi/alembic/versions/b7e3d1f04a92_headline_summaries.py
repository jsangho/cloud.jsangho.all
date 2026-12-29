"""위클리·PLE 리포트 기사의 한국어 요약 `headline_summaries`

Revision ID: b7e3d1f04a92
Revises: a3f9c2e71b54
Create Date: 2026-12-29

`GET /api/data-center/headlines/summary` 가 처음 요청 때 채운다. 원문 본문은 두지
않는다 — 요약(`summary_ko`)과 만든 모델 이름만 남긴다. `url` 은
`wrestling_headlines.url` 과 같은 값이다(외래 키는 걸지 않는다).
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b7e3d1f04a92"
down_revision: str | Sequence[str] | None = "a3f9c2e71b54"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "headline_summaries",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("url", sa.String(1000), nullable=False),
        sa.Column("summary_ko", sa.Text(), nullable=False),
        sa.Column("model", sa.String(100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_headline_summaries_url", "headline_summaries", ["url"], unique=True
    )


def downgrade() -> None:
    op.drop_index("ix_headline_summaries_url", table_name="headline_summaries")
    op.drop_table("headline_summaries")
