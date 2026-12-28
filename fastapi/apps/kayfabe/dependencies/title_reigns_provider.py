from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.title_reign_pg_repository import (
    TitleReignPgRepository,
)
from kayfabe.app.ports.input.title_reigns_use_case import TitleReignsUseCase
from kayfabe.app.ports.output.title_reign_read_repository import (
    TitleReignReadRepository,
)
from kayfabe.app.use_cases.title_reigns_interactor import TitleReignsInteractor


def get_title_reigns_repository(
    db: AsyncSession = Depends(get_db),
) -> TitleReignReadRepository:
    return TitleReignPgRepository(db=db)


def get_title_reigns(
    repository: TitleReignReadRepository = Depends(get_title_reigns_repository),
) -> TitleReignsUseCase:
    return TitleReignsInteractor(repository=repository)
