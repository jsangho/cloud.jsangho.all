"""역대 PLE 결과 `ple_career_results`

Revision ID: e7b3c9d15a42
Revises: d2f6b9a41c58
Create Date: 2026-12-30

`apps/kayfabe/scripts/sync_ple_career_results.py` 가 채우고 데이터 센터 선수 목록의
통산 전적과 `GET /api/data-center/wrestlers/{name}/ple-record` 가 읽는다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "e7b3c9d15a42"
down_revision: str | Sequence[str] | None = "d2f6b9a41c58"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ple_career_results",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("event_title", sa.String(300), nullable=False),
        sa.Column("event_year", sa.Integer(), nullable=False),
        sa.Column("match_key", sa.String(20), nullable=False),
        sa.Column("article_title", sa.String(300), nullable=False),
        sa.Column("outcome", sa.String(10), nullable=False),
        sa.Column("revision_id", sa.BigInteger(), nullable=True),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "event_title",
            "match_key",
            "article_title",
            name="uq_ple_career_results_event_match_person",
        ),
    )
    op.create_index(
        "ix_ple_career_results_event_title", "ple_career_results", ["event_title"]
    )
    op.create_index(
        "ix_ple_career_results_event_year", "ple_career_results", ["event_year"]
    )
    op.create_index(
        "ix_ple_career_results_article_title", "ple_career_results", ["article_title"]
    )


def downgrade() -> None:
    op.drop_index("ix_ple_career_results_article_title", table_name="ple_career_results")
    op.drop_index("ix_ple_career_results_event_year", table_name="ple_career_results")
    op.drop_index("ix_ple_career_results_event_title", table_name="ple_career_results")
    op.drop_table("ple_career_results")
