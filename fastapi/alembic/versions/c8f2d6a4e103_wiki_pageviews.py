"""선수 위키 문서 일별 조회수 `wiki_pageviews`

Revision ID: c8f2d6a4e103
Revises: b5c3e8f19a27
Create Date: 2026-12-28

`apps/kayfabe/scripts/collect_wrestler_pageviews.py`가 채운다. `(article_title, day)`
유일 — 같은 날을 다시 받으면 덮어쓴다(지난 날의 값은 확정값이라 바뀌지 않는다).
예측에 쓸 때의 누수 규칙은 ORM 독스트링에 있다(`day < 대회일`만).
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "c8f2d6a4e103"
down_revision: str | Sequence[str] | None = "b5c3e8f19a27"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "wiki_pageviews",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("wrestler_name", sa.String(200), nullable=False),
        sa.Column("article_title", sa.String(300), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("views", sa.Integer(), nullable=False),
        sa.Column(
            "collected_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("article_title", "day", name="uq_wiki_pageviews_article_day"),
    )
    op.create_index("ix_wiki_pageviews_wrestler_name", "wiki_pageviews", ["wrestler_name"])


def downgrade() -> None:
    op.drop_index("ix_wiki_pageviews_wrestler_name", table_name="wiki_pageviews")
    op.drop_table("wiki_pageviews")
