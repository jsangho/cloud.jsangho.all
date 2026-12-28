"""대회 관중 수 · 경기 시간 칸

Revision ID: a91e4c7d2f58
Revises: c3d57e9b14af
Create Date: 2026-12-28

위키 대회 문서에서 읽는 두 값을 담는다(`apps/kayfabe/scripts/backfill_event_facts_from_wiki.py`).
둘 다 **비어 있을 수 있는 칸**이다 — 위키가 적지 않았거나 짝을 못 지은 경기는
`NULL`로 남고, 0으로 채우지 않는다.

`downgrade()`는 두 칸만 떨어뜨린다. 다시 채우려면 백필을 한 번 더 돌리면 된다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a91e4c7d2f58"
down_revision: str | Sequence[str] | None = "c3d57e9b14af"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("ple_events", sa.Column("attendance", sa.Integer(), nullable=True))
    op.add_column(
        "ple_matches", sa.Column("duration_seconds", sa.Integer(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("ple_matches", "duration_seconds")
    op.drop_column("ple_events", "attendance")
