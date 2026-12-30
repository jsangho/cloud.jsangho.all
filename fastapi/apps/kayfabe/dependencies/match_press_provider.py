from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.match_press_pg_repository import (
    MatchPressPgRepository,
)
from kayfabe.app.ports.input.match_press_use_case import MatchPressUseCase
from kayfabe.app.ports.output.match_press_read_repository import (
    MatchPressReadRepository,
)
from kayfabe.app.use_cases.match_press_interactor import MatchPressInteractor


def get_match_press_repository(
    db: AsyncSession = Depends(get_db),
) -> MatchPressReadRepository:
    return MatchPressPgRepository(db=db)


def get_match_press_use_case(
    repository: MatchPressReadRepository = Depends(get_match_press_repository),
) -> MatchPressUseCase:
    return MatchPressInteractor(repository=repository)
