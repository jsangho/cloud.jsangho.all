"""헤드라인 본문에 나온 명부 이름 `wrestling_headlines.body_names`

Revision ID: a3f9c2e71b54
Revises: e6c1f3a8d920
Create Date: 2026-12-28

본문 글은 두지 않는다 — 수집할 때 RSS 요약에서 찾은 명부 이름만 JSON 목록으로 남긴다.
제목이 이름을 감춘 기사(가면 선수 등)를 주목도 급상승 근거로 잇는 데 쓴다. NULL은
이 칸이 생기기 전에 넣은 행이고, 다음 수집이 피드에 남아 있는 것부터 채운다.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a3f9c2e71b54"
down_revision: str | Sequence[str] | None = "e6c1f3a8d920"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("wrestling_headlines", sa.Column("body_names", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("wrestling_headlines", "body_names")
