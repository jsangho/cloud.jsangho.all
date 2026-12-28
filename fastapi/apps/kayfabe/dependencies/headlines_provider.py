from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.wrestling_headline_pg_repository import (
    WrestlingHeadlinePgRepository,
)
from kayfabe.app.ports.input.headlines_use_case import HeadlinesUseCase
from kayfabe.app.use_cases.headlines_interactor import HeadlinesInteractor


def get_headlines(db: AsyncSession = Depends(get_db)) -> HeadlinesUseCase:
    return HeadlinesInteractor(repository=WrestlingHeadlinePgRepository(db=db))
