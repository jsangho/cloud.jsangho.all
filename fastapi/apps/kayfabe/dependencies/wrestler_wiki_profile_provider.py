from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.wrestler_wiki_profile_pg_repository import (
    WrestlerWikiProfilePgRepository,
)
from kayfabe.app.ports.input.wrestler_wiki_profile_use_case import (
    WrestlerWikiProfileUseCase,
)
from kayfabe.app.ports.output.wrestler_wiki_profile_read_repository import (
    WrestlerWikiProfileReadRepository,
)
from kayfabe.app.use_cases.wrestler_wiki_profile_interactor import (
    WrestlerWikiProfileInteractor,
)


def get_wrestler_wiki_profile_repository(
    db: AsyncSession = Depends(get_db),
) -> WrestlerWikiProfileReadRepository:
    return WrestlerWikiProfilePgRepository(db=db)


def get_wrestler_wiki_profile_use_case(
    repository: WrestlerWikiProfileReadRepository = Depends(
        get_wrestler_wiki_profile_repository
    ),
) -> WrestlerWikiProfileUseCase:
    return WrestlerWikiProfileInteractor(repository=repository)
