from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.event_wiki_profile_pg_repository import (
    EventWikiProfilePgRepository,
)
from kayfabe.app.ports.input.event_wiki_profile_use_case import (
    EventWikiProfileUseCase,
)
from kayfabe.app.ports.output.event_wiki_profile_read_repository import (
    EventWikiProfileReadRepository,
)
from kayfabe.app.use_cases.event_wiki_profile_interactor import (
    EventWikiProfileInteractor,
)


def get_event_wiki_profile_repository(
    db: AsyncSession = Depends(get_db),
) -> EventWikiProfileReadRepository:
    return EventWikiProfilePgRepository(db=db)


def get_event_wiki_profile_use_case(
    repository: EventWikiProfileReadRepository = Depends(
        get_event_wiki_profile_repository
    ),
) -> EventWikiProfileUseCase:
    return EventWikiProfileInteractor(repository=repository)
