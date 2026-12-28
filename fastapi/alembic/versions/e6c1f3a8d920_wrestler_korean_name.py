"""선수 한글 표기 `wrestlers.korean_name` + 현재 활동명 두 칸

Revision ID: e6c1f3a8d920
Revises: d4a7e2c95b18
Create Date: 2026-12-28

명부 CSV(`wwe_active_roster_cleaned.csv`)의 끝 칸에서 `load_wrestlers_csv.py`가 채운다.
뉴스 제목 번역의 용어집으로 쓴다(비선수는 `wwe_staff.korean_ring_name`이 이미 있다).
`active_ring_name`·`active_korean_name`은 `name`과 다른 이름으로 활동 중인 선수(가면
기믹)의 지금 이름 — 기사 매칭이 두 이름을 다 본다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "e6c1f3a8d920"
down_revision: str | Sequence[str] | None = "d4a7e2c95b18"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("wrestlers", sa.Column("korean_name", sa.String(150), nullable=True))
    op.add_column(
        "wrestlers", sa.Column("active_ring_name", sa.String(150), nullable=True)
    )
    op.add_column(
        "wrestlers", sa.Column("active_korean_name", sa.String(150), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("wrestlers", "active_korean_name")
    op.drop_column("wrestlers", "active_ring_name")
    op.drop_column("wrestlers", "korean_name")
