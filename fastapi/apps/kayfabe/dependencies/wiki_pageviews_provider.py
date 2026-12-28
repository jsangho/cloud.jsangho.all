from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.riser_evidence_pg_repository import (
    RiserEvidencePgRepository,
)
from kayfabe.adapter.outbound.pg.wiki_pageview_pg_repository import (
    WikiPageviewPgRepository,
)
from kayfabe.app.ports.input.wiki_pageviews_use_case import WikiPageviewsUseCase
from kayfabe.app.ports.output.wiki_pageview_read_repository import (
    WikiPageviewReadRepository,
)
from kayfabe.app.use_cases.wiki_pageviews_interactor import WikiPageviewsInteractor


def get_wiki_pageviews_repository(
    db: AsyncSession = Depends(get_db),
) -> WikiPageviewReadRepository:
    return WikiPageviewPgRepository(db=db)


def get_wiki_pageviews(
    repository: WikiPageviewReadRepository = Depends(get_wiki_pageviews_repository),
    db: AsyncSession = Depends(get_db),
) -> WikiPageviewsUseCase:
    return WikiPageviewsInteractor(
        repository=repository, evidence=RiserEvidencePgRepository(db=db)
    )
