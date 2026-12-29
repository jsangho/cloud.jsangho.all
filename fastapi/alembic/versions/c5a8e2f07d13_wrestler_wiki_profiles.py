"""선수 영어 위키백과 프로필 `wrestler_wiki_profiles`

Revision ID: c5a8e2f07d13
Revises: b7e3d1f04a92
Create Date: 2026-12-29

`apps/kayfabe/scripts/collect_wrestler_wiki_profiles.py` 가 채우고
`GET /api/data-center/wrestlers/{name}/wiki` 가 읽는다. 선수당 한 행 —
`wrestler_name` 은 `wrestlers.name` 과 같은 값이다(외래 키는 걸지 않는다).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "c5a8e2f07d13"
down_revision: str | Sequence[str] | None = "b7e3d1f04a92"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "wrestler_wiki_profiles",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("wrestler_name", sa.String(200), nullable=False),
        sa.Column("article_title", sa.String(300), nullable=False),
        sa.Column("article_url", sa.String(600), nullable=False),
        sa.Column("revision_id", sa.BigInteger(), nullable=True),
        sa.Column("ring_names", postgresql.JSONB(), nullable=False),
        sa.Column("debut", sa.String(100), nullable=True),
        sa.Column("retired", sa.String(100), nullable=True),
        sa.Column("lead_text", sa.Text(), nullable=False),
        sa.Column("lead_hash", sa.String(64), nullable=False),
        sa.Column("summary_ko", sa.Text(), nullable=True),
        sa.Column("summary_model", sa.String(100), nullable=True),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_wrestler_wiki_profiles_wrestler_name",
        "wrestler_wiki_profiles",
        ["wrestler_name"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_wrestler_wiki_profiles_wrestler_name", table_name="wrestler_wiki_profiles"
    )
    op.drop_table("wrestler_wiki_profiles")
