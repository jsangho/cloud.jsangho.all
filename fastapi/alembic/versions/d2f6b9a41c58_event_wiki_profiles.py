"""대회 영어 위키백과 첫머리 `event_wiki_profiles`

Revision ID: d2f6b9a41c58
Revises: c5a8e2f07d13
Create Date: 2026-12-29

`apps/kayfabe/scripts/collect_event_wiki_profiles.py` 가 채우고
`GET /api/data-center/events/{slug}/wiki` 가 읽는다. 대회당 한 행 —
`event_slug` 는 `ple_events.slug` 와 같은 값이다(외래 키는 걸지 않는다).
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "d2f6b9a41c58"
down_revision: str | Sequence[str] | None = "c5a8e2f07d13"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "event_wiki_profiles",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("event_slug", sa.String(64), nullable=False),
        sa.Column("article_title", sa.String(300), nullable=False),
        sa.Column("article_url", sa.String(600), nullable=False),
        sa.Column("revision_id", sa.BigInteger(), nullable=True),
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
        "ix_event_wiki_profiles_event_slug",
        "event_wiki_profiles",
        ["event_slug"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_event_wiki_profiles_event_slug", table_name="event_wiki_profiles")
    op.drop_table("event_wiki_profiles")
